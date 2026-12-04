"""MR gate demo: real camera picture with virtual FPV gates anchored to an ArUco marker.

The window this opens is what goes into the goggles: run it full screen, then stream the screen
with shramko-goggles-link (Goggles 3) or orchestrator/bridge_goggles2.py (Goggles 2 / Integra).

    python mr_gates.py --print-marker          # writes marker_0.png: print it (or show it on a phone)
    python mr_gates.py                         # webcam 0, marker printed 10 cm wide
    python mr_gates.py --camera 1 --marker-size 0.15 --fullscreen

The marker is the floor of the course: gates stand on it like on the ground, their positions
are in metres from the marker centre (COURSE below). Later the same code takes a USB FPV
receiver (it shows up as a webcam) instead of the laptop camera.

Keys: q / Esc quit, r reset the lap, f full screen on/off.
"""
import argparse
import time

import cv2
import numpy as np

ARUCO = cv2.aruco.DICT_4X4_50
MARKER_ID = 0
OUT_W, OUT_H = 1920, 1080                 # the goggles' picture
GATE_COLOR = (180, 40, 230)               # BGR magenta
PASSED_COLOR = (60, 200, 60)
NEXT_COLOR = (0, 215, 255)
POSE_HOLD_S = 0.4                         # keep the last pose this long when the marker is lost

# (x, y, yaw degrees, width, height, bar thickness) in metres on the marker plane.
# Desk scale for the webcam demo; scale up with --scale for a room.
COURSE = [
    (0.00, 0.08, 0, 0.16, 0.16, 0.025),
    (0.18, 0.50, 30, 0.16, 0.16, 0.025),
    (-0.10, 0.80, -20, 0.16, 0.16, 0.025),
    (0.10, 1.10, 0, 0.20, 0.20, 0.03),
]


def make_marker(path, pixels=800):
    dictionary = cv2.aruco.getPredefinedDictionary(ARUCO)
    img = cv2.aruco.generateImageMarker(dictionary, MARKER_ID, pixels)
    img = cv2.copyMakeBorder(img, 80, 80, 80, 80, cv2.BORDER_CONSTANT, value=255)
    cv2.imwrite(path, img)
    return path


def camera_matrix(w, h, hfov_deg=70.0):
    f = (w / 2) / np.tan(np.radians(hfov_deg) / 2)
    return np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], dtype=np.float64)


class Gate:
    def __init__(self, x, y, yaw, w, h, t, scale=1.0, wall=False):
        # floor: marker lies on the floor (z up). wall: marker stands upright facing the camera, so the
        # course runs out of the marker (its z) toward the camera and "up" is the marker's y.
        M = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float) if wall else np.eye(3)
        self.c = M @ (np.array([x, y, 0.0]) * scale)
        self.w, self.h, self.t = w * scale, h * scale, t * scale
        a = np.radians(yaw)
        self.u = M @ np.array([np.cos(a), np.sin(a), 0.0])     # along the gate, on the ground
        self.n = M @ np.array([-np.sin(a), np.cos(a), 0.0])    # gate normal (flight direction)
        self.z = M @ np.array([0.0, 0.0, 1.0])                 # up
        self.passed = False
        self.last_side = None

    def corner(self, s, z):
        return self.c + self.u * s + self.z * z

    def bars(self):
        """Four quads (3D) making the frame: left, right, top, bottom post-to-post."""
        w2, h, t = self.w / 2, self.h, self.t
        q = []
        for s0, s1 in ((-w2 - t, -w2), (w2, w2 + t)):          # posts
            q.append([self.corner(s0, 0), self.corner(s1, 0), self.corner(s1, h + t), self.corner(s0, h + t)])
        q.append([self.corner(-w2, h), self.corner(w2, h), self.corner(w2, h + t), self.corner(-w2, h + t)])
        q.append([self.corner(-w2, 0), self.corner(w2, 0), self.corner(w2, t), self.corner(-w2, t)])
        return np.array(q)

    def check_pass(self, cam):
        """True once, when the camera crosses the gate plane inside the opening (forward direction)."""
        d = cam - self.c
        side = float(np.dot(d, self.n))
        crossed = self.last_side is not None and (self.last_side < 0) != (side < 0)   # either direction
        self.last_side = side
        if crossed and abs(np.dot(d, self.u)) < self.w / 2 and 0 < np.dot(d, self.z) < self.h:
            self.passed = True
            return True
        return False


class Tracker:
    def __init__(self, marker_size):
        self.detector = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(ARUCO),
                                                cv2.aruco.DetectorParameters())
        s = marker_size / 2
        # marker corners in its own frame: x right, y up (in the marker plane), z out of the marker
        self.obj = np.array([[-s, s, 0], [s, s, 0], [s, -s, 0], [-s, -s, 0]], dtype=np.float64)
        self.pose = None
        self.pose_t = 0.0

    def update(self, frame, K, now):
        corners, ids, _ = self.detector.detectMarkers(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        if ids is not None:
            for c, i in zip(corners, ids.flatten()):
                if i == MARKER_ID:
                    ok, rvec, tvec = cv2.solvePnP(self.obj, c.reshape(4, 2).astype(np.float64), K, None,
                                                  flags=cv2.SOLVEPNP_IPPE_SQUARE)
                    if ok:
                        self.pose, self.pose_t = (rvec, tvec), now
                        return 'tracking'
        if self.pose is not None and now - self.pose_t < POSE_HOLD_S:
            return 'holding'
        self.pose = None
        return 'lost'


def draw_gates(img, gates, pose, K, next_i):
    rvec, tvec = pose
    R, _ = cv2.Rodrigues(rvec)
    order = sorted(range(len(gates)), key=lambda i: -np.linalg.norm(R @ gates[i].c + tvec.ravel()))
    overlay = img.copy()
    for i in order:                                   # far to near
        g = gates[i]
        color = PASSED_COLOR if g.passed else (NEXT_COLOR if i == next_i else GATE_COLOR)
        for quad in g.bars():
            cam_pts = (R @ quad.T).T + tvec.ravel()
            if np.any(cam_pts[:, 2] <= 0.01):         # behind the camera
                continue
            pts, _ = cv2.projectPoints(quad, rvec, tvec, K, None)
            cv2.fillConvexPoly(overlay, pts.reshape(-1, 2).astype(np.int32), color, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.85, img, 0.15, 0, img)


def camera_position(pose):
    rvec, tvec = pose
    R, _ = cv2.Rodrigues(rvec)
    return (-R.T @ tvec).ravel()


def hud(img, lines, status):
    color = {'tracking': (80, 220, 80), 'holding': (0, 200, 255), 'lost': (60, 60, 255)}[status]
    cv2.rectangle(img, (20, 20), (520, 40 + 44 * len(lines)), (0, 0, 0), -1)
    for i, text in enumerate(lines):
        cv2.putText(img, text, (36, 64 + 44 * i), cv2.FONT_HERSHEY_SIMPLEX, 1.1,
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


def process(frame, tracker, gates, K, now, lap):
    status = tracker.update(frame, K, now)
    next_i = next((i for i, g in enumerate(gates) if not g.passed), None)
    if tracker.pose is not None:
        if status == 'tracking' and next_i is not None and gates[next_i].check_pass(camera_position(tracker.pose)):
            lap['times'].append(now - lap['start'])
            next_i = next((i for i, g in enumerate(gates) if not g.passed), None)
        draw_gates(frame, gates, tracker.pose, K, next_i)
    done = sum(g.passed for g in gates)
    lines = [{'tracking': 'MARKER OK', 'holding': 'MARKER HOLD', 'lost': 'MARKER LOST - show marker 0'}[status],
             'GATES %d/%d' % (done, len(gates))]
    if done == len(gates) and lap['times']:
        lines.append('LAP %.2f s' % lap['times'][-1])
    else:
        lines.append('TIME %.1f s' % (now - lap['start']))
    hud(frame, lines, status)
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--camera', type=int, default=0, help='camera index (USB FPV receivers show up as one)')
    ap.add_argument('--marker-size', type=float, default=0.10, help='printed marker width in metres')
    ap.add_argument('--scale', type=float, default=1.0, help='course scale (e.g. 10 for a room)')
    ap.add_argument('--hfov', type=float, default=70.0, help='camera horizontal field of view, degrees')
    ap.add_argument('--wall', action='store_true',
                    help='marker stands upright facing the camera (phone held up, sheet on a wall); '
                         'default: marker lies flat on the floor or desk')
    ap.add_argument('--fullscreen', action='store_true')
    ap.add_argument('--print-marker', action='store_true', help='write marker_0.png and exit')
    args = ap.parse_args()
    if args.print_marker:
        print('wrote', make_marker('marker_0.png'), '- print it %d cm wide (black square)' % (args.marker_size * 100))
        return
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit('Camera %d did not open. On macOS allow the camera for this terminal '
                         '(System Settings > Privacy & Security > Camera).' % args.camera)
    gates = [Gate(*g, scale=args.scale, wall=args.wall) for g in COURSE]
    tracker = Tracker(args.marker_size)
    win = 'MR Gates'
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    full = args.fullscreen
    cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
    lap = {'start': time.monotonic(), 'times': []}
    K = None
    while True:
        ok, frame = cap.read()
        if not ok:
            time.sleep(0.01)
            continue
        if K is None:
            K = camera_matrix(frame.shape[1], frame.shape[0], args.hfov)
        out = to_goggles_frame(process(frame, tracker, gates, K, time.monotonic(), lap))
        cv2.imshow(win, out)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):
            break
        if key == ord('r'):
            gates = [Gate(*g, scale=args.scale, wall=args.wall) for g in COURSE]
            lap = {'start': time.monotonic(), 'times': []}
        if key == ord('f'):
            full = not full
            cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN,
                                  cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
