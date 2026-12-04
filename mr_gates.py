"""Bangguseok Drone AR Simulator - real camera picture + virtual FPV gates anchored to ArUco markers.

The window this opens is what goes into the goggles: run it full screen, then stream the screen
with shramko-goggles-link (Goggles 3) or orchestrator/bridge_goggles2.py (Goggles 2 / Integra).

    python mr_gates.py --print-markers                    # marker PNGs for the course (print them)
    python mr_gates.py                                    # courses/desk.json, webcam 0
    python mr_gates.py --course courses/desk_wall.json    # marker held up / on a wall
    python mr_gates.py --course courses/room.json --camera 1 --calib calib.json --fullscreen
    python mr_gates.py --edit --course courses/my.json    # build a course: place gates with the camera

World frame: metres, x right, y forward, z up, floor at z = 0. A course file lists the markers
(where each printed marker is in the world) and the gates. Any marker of the course that the
camera sees gives the camera pose; more markers = steadier gates and a bigger playable area.

Play keys:  q/Esc quit  r restart lap  f full screen  e edit mode
Edit keys:  g add gate where the camera looks  n next gate  [ ] turn  i/k forward/back  j/l left/right
            u/o lower/raise  -/= smaller/bigger  x delete  s save  e back to play
"""
import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np

ARUCO = cv2.aruco.DICT_4X4_50
OUT_W, OUT_H = 1920, 1080                 # the goggles' picture
GATE_COLOR = (180, 40, 230)               # BGR magenta
PASSED_COLOR = (60, 200, 60)
NEXT_COLOR = (0, 215, 255)
SELECTED_COLOR = (255, 160, 0)
POSE_HOLD_S = 0.4                         # keep the last pose this long when no marker is seen
MAX_REPROJ_PX = 8.0                       # reject a pose whose markers reproject worse than this
SMOOTH = 0.45                             # 0 = frozen, 1 = no smoothing (per frame, adaptive below)
HERE = Path(__file__).resolve().parent

DEFAULT_COURSE = {
    'name': 'desk',
    'markers': [{'id': 0, 'size': 0.10, 'pos': [0, 0, 0], 'plane': 'floor', 'yaw': 0}],
    'gates': [
        {'pos': [0.00, 0.08], 'yaw': 0, 'w': 0.16, 'h': 0.16},
        {'pos': [0.18, 0.50], 'yaw': 30, 'w': 0.16, 'h': 0.16},
        {'pos': [-0.10, 0.80], 'yaw': -20, 'w': 0.16, 'h': 0.16},
        {'pos': [0.10, 1.10], 'yaw': 0, 'w': 0.20, 'h': 0.20},
    ],
}


# ---------------------------------------------------------------------------------------------
# Course: markers and gates in world coordinates
# ---------------------------------------------------------------------------------------------

def _rot_z(deg):
    a = np.radians(deg)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])


def marker_corners(m, scale=1.0):
    """World corners (TL, TR, BR, BL as ArUco orders them) of one course marker.

    plane 'floor': lying flat, its top edge pointing to +y (turned by yaw).
    plane 'wall':  standing upright, facing -y (toward a camera at the start), turned by yaw."""
    c = np.array(m['pos'], float) * scale
    s = m['size'] / 2                     # printed size is real: never scaled
    R = _rot_z(m.get('yaw', 0))
    if m.get('plane', 'floor') == 'wall':
        ux, uy = R @ [1, 0, 0], np.array([0, 0, 1.0])
    else:
        ux, uy = R @ [1, 0, 0], R @ [0, 1, 0]
    return np.array([c - ux * s + uy * s, c + ux * s + uy * s, c + ux * s - uy * s, c - ux * s - uy * s])


class Gate:
    def __init__(self, g, scale=1.0):
        self.spec = dict(g)
        self.scale = scale
        self.passed = False
        self.last_side = None

    # geometry, recomputed from spec so edits apply at once
    @property
    def c(self):
        x, y = self.spec['pos']
        return np.array([x, y, self.spec.get('z0', 0.0)]) * self.scale

    @property
    def u(self):
        return _rot_z(self.spec.get('yaw', 0)) @ np.array([1.0, 0, 0])

    @property
    def n(self):
        return _rot_z(self.spec.get('yaw', 0)) @ np.array([0, 1.0, 0])

    w = property(lambda self: self.spec.get('w', 0.16) * self.scale)
    h = property(lambda self: self.spec.get('h', 0.16) * self.scale)
    t = property(lambda self: self.spec.get('t', self.spec.get('w', 0.16) * 0.15) * self.scale)

    def corner(self, s, z):
        return self.c + self.u * s + np.array([0, 0, z])

    def bars(self):
        """Four quads (3D world) making the frame: two posts, top bar, bottom bar."""
        w2, h, t = self.w / 2, self.h, self.t
        q = []
        for s0, s1 in ((-w2 - t, -w2), (w2, w2 + t)):
            q.append([self.corner(s0, 0), self.corner(s1, 0), self.corner(s1, h + t), self.corner(s0, h + t)])
        q.append([self.corner(-w2, h), self.corner(w2, h), self.corner(w2, h + t), self.corner(-w2, h + t)])
        q.append([self.corner(-w2, 0), self.corner(w2, 0), self.corner(w2, t), self.corner(-w2, t)])
        return np.array(q)

    def top_point(self):
        return self.corner(0, self.h + self.t * 2.5)

    def check_pass(self, cam):
        """True once, when the camera crosses the gate plane inside the opening (either direction)."""
        d = cam - self.c
        side = float(np.dot(d, self.n))
        crossed = self.last_side is not None and (self.last_side < 0) != (side < 0)
        self.last_side = side
        if crossed and abs(np.dot(d, self.u)) < self.w / 2 and 0 < d[2] < self.h:
            self.passed = True
            return True
        return False


class Course:
    def __init__(self, data, scale=1.0):
        self.data = data
        self.scale = scale
        self.markers = {m['id']: marker_corners(m, scale) for m in data['markers']}
        self.gates = [Gate(g, scale) for g in data['gates']]

    @classmethod
    def load(cls, path, scale=1.0, marker_cm=None):
        data = json.loads(json.dumps(DEFAULT_COURSE)) if path is None else json.loads(Path(path).read_text(encoding='utf-8'))
        if marker_cm:                     # printed size override; a one-marker course grows its gates with it
            if len(data['markers']) == 1 and scale == 1.0:
                scale = marker_cm / 100 / data['markers'][0]['size']
            for mk in data['markers']:
                mk['size'] = marker_cm / 100
        return cls(data, scale)

    def save(self, path):
        self.data['gates'] = [g.spec for g in self.gates]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding='utf-8')

    def restart(self):
        self.gates = [Gate(g.spec, self.scale) for g in self.gates]


# ---------------------------------------------------------------------------------------------
# Tracking: all visible course markers -> one camera pose, checked and smoothed
# ---------------------------------------------------------------------------------------------

def camera_matrix(w, h, hfov_deg=70.0):
    f = (w / 2) / np.tan(np.radians(hfov_deg) / 2)
    return np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], dtype=np.float64)


def load_calib(path):
    d = json.loads(Path(path).read_text())
    return np.array(d['K'], float), np.array(d['dist'], float), tuple(d.get('size', (0, 0)))


def _quat(R):
    q = np.empty(4)
    tr = np.trace(R)
    if tr > 0:
        s = np.sqrt(tr + 1.0) * 2
        q[:] = [0.25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(1.0 + R[i, i] - R[j, j] - R[k, k]) * 2
        q[0] = (R[k, j] - R[j, k]) / s
        q[1 + i] = 0.25 * s
        q[1 + j] = (R[j, i] + R[i, j]) / s
        q[1 + k] = (R[k, i] + R[i, k]) / s
    return q / np.linalg.norm(q)


def _rotm(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Tracker:
    """Camera pose (world -> camera) from every visible course marker."""

    def __init__(self, course, K, dist=None):
        self.course = course
        self.K, self.dist = K, (dist if dist is not None else np.zeros(5))
        self.detector = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(ARUCO),
                                                cv2.aruco.DetectorParameters())
        self.pose = None          # (R, t) smoothed
        self.pose_t = 0.0
        self.seen = []
        self.error = 0.0

    def _solve(self, obj, img):
        if len(obj) == 4:                 # one marker: planar solver (its corners are coplanar)
            ok, rvec, tvec = cv2.solvePnP(obj, img, self.K, self.dist, flags=cv2.SOLVEPNP_IPPE)
        else:
            ok, rvec, tvec = cv2.solvePnP(obj, img, self.K, self.dist, flags=cv2.SOLVEPNP_SQPNP)
            if ok:
                rvec, tvec = cv2.solvePnPRefineLM(obj, img, self.K, self.dist, rvec, tvec)
        if not ok:
            return None
        proj, _ = cv2.projectPoints(obj, rvec, tvec, self.K, self.dist)
        err = float(np.sqrt(np.mean(np.sum((proj.reshape(-1, 2) - img) ** 2, axis=1))))
        R, _ = cv2.Rodrigues(rvec)
        return R, tvec.ravel(), err

    def _smooth(self, R, t, now):
        if self.pose is None or now - self.pose_t > POSE_HOLD_S:
            return R, t
        R0, t0 = self.pose
        cam_new, cam_old = -R.T @ t, -R0.T @ t0
        jump = np.linalg.norm(cam_new - cam_old) / max(np.linalg.norm(cam_old), 1e-6)
        a = min(1.0, SMOOTH + 2.0 * jump)            # fast moves follow at once, jitter is damped
        q0, q1 = _quat(R0), _quat(R)
        if np.dot(q0, q1) < 0:
            q1 = -q1
        q = (1 - a) * q0 + a * q1
        Rs = _rotm(q / np.linalg.norm(q))
        cam = (1 - a) * cam_old + a * cam_new
        return Rs, -Rs @ cam

    def update(self, frame, now):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
        corners, ids, _ = self.detector.detectMarkers(gray)
        obj, img, self.seen = [], [], []
        if ids is not None:
            for c, i in zip(corners, ids.flatten()):
                if int(i) in self.course.markers:
                    obj.append(self.course.markers[int(i)])
                    img.append(c.reshape(4, 2))
                    self.seen.append(int(i))
        if obj:
            res = self._solve(np.concatenate(obj).astype(np.float64), np.concatenate(img).astype(np.float64))
            if res is not None and res[2] < MAX_REPROJ_PX:
                R, t, self.error = res
                self.pose = self._smooth(R, t, now)
                self.pose_t = now
                return 'tracking'
        if self.pose is not None and now - self.pose_t < POSE_HOLD_S:
            return 'holding'
        self.pose = None
        return 'lost'

    def camera_position(self):
        R, t = self.pose
        return -R.T @ t

    def look_point(self, max_dist=5.0):
        """Where the camera's centre ray meets the floor (z = 0), or a point ahead when it does not."""
        R, t = self.pose
        cam = -R.T @ t
        fwd = R.T @ np.array([0, 0, 1.0])
        if fwd[2] < -0.05:
            d = min(-cam[2] / fwd[2], max_dist)
        else:
            d = 0.6 * self.course.scale
        p = cam + fwd * d
        flat = np.array([fwd[0], fwd[1], 0.0])
        return np.array([p[0], p[1]]), flat / (np.linalg.norm(flat) or 1.0)

    def project_poly(self, pts, near=0.02):
        """Polygon clipped against the camera's near plane, in pixels (None when nothing is in front)."""
        R, t = self.pose
        P = (R @ np.asarray(pts, float).T).T + t
        out = []
        for a, b in zip(P, np.roll(P, -1, axis=0)):
            if a[2] >= near:
                out.append(a)
            if (a[2] >= near) != (b[2] >= near):
                out.append(a + (b - a) * (near - a[2]) / (b[2] - a[2]))
        if len(out) < 3:
            return None
        cam = np.array(out)
        p, _ = cv2.projectPoints(cam, np.zeros(3), np.zeros(3), self.K, self.dist)
        return p.reshape(-1, 2)

    def project(self, pts):
        R, t = self.pose
        cam = (R @ np.asarray(pts, float).T).T + t
        if np.any(cam[:, 2] <= 0.01):
            return None
        rvec, _ = cv2.Rodrigues(R)
        p, _ = cv2.projectPoints(np.asarray(pts, float), rvec, t, self.K, self.dist)
        return p.reshape(-1, 2)


# ---------------------------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------------------------

def draw_gates(img, tracker, gates, next_i, selected=None):
    R, t = tracker.pose
    order = sorted(range(len(gates)), key=lambda i: -np.linalg.norm(R @ gates[i].c + t))
    overlay = img.copy()
    for i in order:                                   # far to near
        g = gates[i]
        color = SELECTED_COLOR if i == selected else (
            PASSED_COLOR if g.passed else (NEXT_COLOR if i == next_i else GATE_COLOR))
        for quad in g.bars():
            pts = tracker.project_poly(quad)
            if pts is not None:
                cv2.fillConvexPoly(overlay, pts.astype(np.int32), color, cv2.LINE_AA)
        label = tracker.project([g.top_point()])
        if label is not None:
            x, y = label[0].astype(int)
            if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
                cv2.putText(overlay, str(i + 1), (x - 12, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 6, cv2.LINE_AA)
                cv2.putText(overlay, str(i + 1), (x - 12, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.85, img, 0.15, 0, img)


def draw_marker_outlines(img, tracker):
    for mid in tracker.seen:
        pts = tracker.project(tracker.course.markers[mid])
        if pts is not None:
            cv2.polylines(img, [pts.astype(np.int32)], True, (80, 220, 80), 2, cv2.LINE_AA)


def hud(img, lines, status):
    color = {'tracking': (80, 220, 80), 'holding': (0, 200, 255), 'lost': (60, 60, 255)}[status]
    width = max(cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0][0] for t in lines) + 40
    cv2.rectangle(img, (16, 16), (16 + width, 30 + 34 * len(lines)), (0, 0, 0), -1)
    for i, text in enumerate(lines):
        cv2.putText(img, text, (34, 52 + 34 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                    color if i == 0 else (255, 255, 255), 2, cv2.LINE_AA)


def to_goggles_frame(img):
    """Letterbox any camera picture into 1920x1080."""
    h, w = img.shape[:2]
    s = min(OUT_W / w, OUT_H / h)
    resized = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR)
    out = np.zeros((OUT_H, OUT_W, 3), np.uint8)
    y, x = (OUT_H - resized.shape[0]) // 2, (OUT_W - resized.shape[1]) // 2
    out[y:y + resized.shape[0], x:x + resized.shape[1]] = resized
    return out


# ---------------------------------------------------------------------------------------------
# Game and editor
# ---------------------------------------------------------------------------------------------

class Session:
    def __init__(self, course, tracker, course_path=None, edit=False):
        self.course, self.tracker = course, tracker
        self.course_path = course_path
        self.edit = edit
        self.selected = len(course.gates) - 1 if course.gates else None
        self.lap_start = time.monotonic()
        self.laps = []
        self.message, self.message_t = '', 0.0

    def say(self, text):
        self.message, self.message_t = text, time.monotonic()

    def next_gate(self):
        return next((i for i, g in enumerate(self.course.gates) if not g.passed), None)

    def frame(self, frame, now):
        status = self.tracker.update(frame, now)
        gates = self.course.gates
        next_i = self.next_gate()
        if self.tracker.pose is not None:
            if not self.edit and status == 'tracking' and next_i is not None \
                    and gates[next_i].check_pass(self.tracker.camera_position()):
                next_i = self.next_gate()
                if next_i is None:
                    self.laps.append(now - self.lap_start)
                    self.say('LAP %.2f s' % self.laps[-1])
            draw_marker_outlines(frame, self.tracker)
            draw_gates(frame, self.tracker, gates, None if self.edit else next_i,
                       self.selected if self.edit else None)
        state = {'tracking': 'MARKERS %s' % ','.join(map(str, self.tracker.seen)),
                 'holding': 'MARKER HOLD', 'lost': 'NO MARKER - show the course markers'}[status]
        lines = [state]
        if self.edit:
            sel = '-' if self.selected is None else str(self.selected + 1)
            lines += ['EDIT  gates %d  selected %s' % (len(gates), sel),
                      'g add  n next  [ ] turn  ijkl move  u/o height  -/= size  x del  s save  e play']
        else:
            done = sum(g.passed for g in gates)
            lines.append('GATE %d/%d   TIME %.1f s' % (done, len(gates), now - self.lap_start)
                         if next_i is not None else 'FINISHED  r = again')
            if self.laps:
                lines.append('LAST %.2f s   BEST %.2f s' % (self.laps[-1], min(self.laps)))
        if self.message and now - self.message_t < 2.5:
            lines.append(self.message)
        hud(frame, lines, status)
        return frame

    # ---- keys ----
    def key(self, k):
        if k == ord('e'):
            self.edit = not self.edit
            self.restart()
            return
        if k == ord('r'):
            self.restart()
            return
        if not self.edit:
            return
        gates = self.course.gates
        sc = self.course.scale
        g = gates[self.selected].spec if self.selected is not None and gates else None
        if k == ord('g'):
            if self.tracker.pose is None:
                self.say('no marker: cannot place a gate')
                return
            p, fwd = self.tracker.look_point(max_dist=5.0 * sc)
            yaw = float(np.degrees(np.arctan2(-fwd[0], fwd[1])))
            size = gates[-1].spec.get('w', 0.16) if gates else 0.16
            spec = {'pos': [round(p[0] / sc, 3), round(p[1] / sc, 3)], 'yaw': round(yaw), 'w': size, 'h': size}
            gates.append(Gate(spec, sc))
            self.selected = len(gates) - 1
            self.say('gate %d added' % len(gates))
        elif k == ord('n') and gates:
            self.selected = (0 if self.selected is None else self.selected + 1) % len(gates)
        elif g is None:
            return
        elif k in (ord('['), ord(']')):
            g['yaw'] = (g.get('yaw', 0) + (15 if k == ord(']') else -15)) % 360
        elif k in (ord('i'), ord('k'), ord('j'), ord('l')):
            step = 0.05
            yaw = np.radians(g.get('yaw', 0))
            fwd, right = np.array([-np.sin(yaw), np.cos(yaw)]), np.array([np.cos(yaw), np.sin(yaw)])
            d = {ord('i'): fwd, ord('k'): -fwd, ord('l'): right, ord('j'): -right}[k] * step
            g['pos'] = [round(g['pos'][0] + d[0], 3), round(g['pos'][1] + d[1], 3)]
        elif k in (ord('u'), ord('o')):
            g['z0'] = round(max(0.0, g.get('z0', 0.0) + (0.05 if k == ord('o') else -0.05)), 3)
        elif k in (ord('-'), ord('=')):
            f = 1.15 if k == ord('=') else 1 / 1.15
            g['w'] = round(g.get('w', 0.16) * f, 3)
            g['h'] = round(g.get('h', 0.16) * f, 3)
        elif k == ord('x'):
            gates.pop(self.selected)
            self.selected = min(self.selected, len(gates) - 1) if gates else None
        elif k == ord('s'):
            path = self.course_path or HERE / 'courses' / 'my_course.json'
            self.course.save(path)
            self.course_path = path
            self.say('saved %s' % Path(path).name)

    def restart(self):
        self.course.restart()
        self.lap_start = time.monotonic()


def make_markers(course_data, out_dir, pixels=800):
    dictionary = cv2.aruco.getPredefinedDictionary(ARUCO)
    out = []
    for m in course_data['markers']:
        img = cv2.aruco.generateImageMarker(dictionary, m['id'], pixels)
        img = cv2.copyMakeBorder(img, 80, 80, 80, 80, cv2.BORDER_CONSTANT, value=255)
        label = 'id %d  print the black square %.0f cm wide  (%s)' % (m['id'], m['size'] * 100, m.get('plane', 'floor'))
        img = cv2.copyMakeBorder(img, 0, 60, 0, 0, cv2.BORDER_CONSTANT, value=255)
        cv2.putText(img, label, (40, img.shape[0] - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.9, 0, 2, cv2.LINE_AA)
        path = Path(out_dir) / ('marker_%d.png' % m['id'])
        cv2.imwrite(str(path), img)
        out.append((path, m))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--course', help='course JSON (default: built-in desk course, marker 0 flat)')
    ap.add_argument('--camera', type=int, default=0, help='camera index (USB FPV receivers show up as one)')
    ap.add_argument('--scale', type=float, default=1.0, help='scale gate positions and sizes (markers keep '
                                                             'their printed size)')
    ap.add_argument('--marker-cm', type=float, help='printed marker size in cm for every marker (50+ for fast '
                                                      'analog flying); a one-marker course scales its gates with it')
    ap.add_argument('--hfov', type=float, default=70.0, help='camera horizontal field of view without --calib')
    ap.add_argument('--calib', help='calib.json from tools/calibrate.py (needed for wide FPV lenses)')
    ap.add_argument('--edit', action='store_true', help='start in edit mode')
    ap.add_argument('--fullscreen', action='store_true')
    ap.add_argument('--print-markers', action='store_true', help='write marker_<id>.png for the course and exit')
    args = ap.parse_args()
    course = Course.load(args.course, args.scale, args.marker_cm)
    if args.print_markers:
        for path, m in make_markers(course.data, '.'):
            print('wrote %s  (id %d, print %.0f cm wide, %s)' % (path, m['id'], m['size'] * 100, m.get('plane', 'floor')))
        return
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit('Camera %d did not open. On macOS allow the camera for this terminal '
                         '(System Settings > Privacy & Security > Camera).' % args.camera)
    win = 'Bangguseok Drone AR'
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    full = args.fullscreen
    cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
    session = None
    while True:
        ok, frame = cap.read()
        if not ok:
            time.sleep(0.01)
            continue
        if session is None:
            h, w = frame.shape[:2]
            if args.calib:
                K, dist, size = load_calib(args.calib)
                if size and tuple(size) != (w, h) and size[0]:
                    sx, sy = w / size[0], h / size[1]
                    K = K.copy()
                    K[0] *= sx
                    K[1] *= sy
            else:
                K, dist = camera_matrix(w, h, args.hfov), None
            session = Session(course, Tracker(course, K, dist), args.course, args.edit)
        cv2.imshow(win, to_goggles_frame(session.frame(frame, time.monotonic())))
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):
            break
        if key == ord('f'):
            full = not full
            cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
        elif key != 255:
            session.key(key)
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
