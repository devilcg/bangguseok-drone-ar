"""Offline checks with a made-up camera: markers are drawn into a synthetic picture from a known
camera pose, then the tracker has to find that pose again. No webcam needed.

    python -m pytest -q tests
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import mr_gates as m  # noqa: E402

W, H = 1280, 720
K = m.camera_matrix(W, H, 70)


def look_at(cam, target):
    f = np.asarray(target, float) - cam
    f /= np.linalg.norm(f)
    x = np.cross(f, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    y = np.cross(f, x)
    R = np.vstack([x, y, f])
    return R, -R @ cam


def render(course, R, t):
    """Synthetic camera picture of the course markers seen from pose (R, t)."""
    frame = np.full((H, W, 3), (90, 110, 120), np.uint8)
    rvec, _ = cv2.Rodrigues(R)
    dictionary = cv2.aruco.getPredefinedDictionary(m.ARUCO)
    for mid, corners in course.markers.items():
        if np.any((R @ corners.T).T[:, 2] + t[2] <= 0.05):
            continue
        n = 600
        tag = cv2.aruco.generateImageMarker(dictionary, mid, n)
        b = n // 6                                         # white quiet zone around the black square
        tag = cv2.copyMakeBorder(tag, b, b, b, b, cv2.BORDER_CONSTANT, value=255)
        c = corners.mean(axis=0)
        outer = c + (corners - c) * (n + 2 * b) / n
        img_pts, _ = cv2.projectPoints(outer, rvec, t, K, None)
        src = np.float32([[0, 0], [tag.shape[1], 0], [tag.shape[1], tag.shape[0]], [0, tag.shape[0]]])
        Hm = cv2.getPerspectiveTransform(src, img_pts.reshape(4, 2).astype(np.float32))
        warp = cv2.warpPerspective(cv2.cvtColor(tag, cv2.COLOR_GRAY2BGR), Hm, (W, H))
        mask = cv2.warpPerspective(np.full(tag.shape, 255, np.uint8), Hm, (W, H))
        frame[mask > 0] = warp[mask > 0]
    return frame


def course(name):
    return m.Course.load(ROOT / 'courses' / ('%s.json' % name))


def test_single_floor_marker_pose():
    c = course('desk')
    cam = np.array([0.02, -0.30, 0.30])
    R, t = look_at(cam, [0, 0.12, 0])
    tr = m.Tracker(c, K)
    assert tr.update(render(c, R, t), 0.0) == 'tracking'
    assert np.linalg.norm(tr.camera_position() - cam) < 0.01
    assert tr.error < 2


def test_wall_marker_pose():
    c = course('desk_wall')
    cam = np.array([0.0, -0.6, 0.15])
    R, t = look_at(cam, [0, 0, 0.12])
    tr = m.Tracker(c, K)
    assert tr.update(render(c, R, t), 0.0) == 'tracking'
    # head-on to one small marker, a few degrees of tilt and a few cm of height look alike
    assert np.linalg.norm(tr.camera_position() - cam) < 0.04


def test_room_course_uses_several_markers_and_any_one_is_enough():
    c = course('room')
    cam = np.array([0.75, -1.2, 1.3])
    R, t = look_at(cam, [0.75, 0.75, 0])
    tr = m.Tracker(c, K)
    assert tr.update(render(c, R, t), 0.0) == 'tracking'
    assert len(tr.seen) >= 3
    assert np.linalg.norm(tr.camera_position() - cam) < 0.03
    # only marker 3 in view (the others hidden): same world pose
    only3 = m.Course(json.loads(json.dumps(c.data)))
    only3.markers = {3: c.markers[3]}
    cam2 = np.array([1.5, 0.6, 1.0])
    R2, t2 = look_at(cam2, [1.5, 1.5, 0])
    tr2 = m.Tracker(c, K)
    assert tr2.update(render(only3, R2, t2), 0.0) == 'tracking'
    assert tr2.seen == [3]
    assert np.linalg.norm(tr2.camera_position() - cam2) < 0.05


def test_smoothing_damps_jitter_but_follows_moves():
    c = course('desk')
    tr = m.Tracker(c, K)
    cam = np.array([0.0, -0.30, 0.30])
    R, t = look_at(cam, [0, 0.12, 0])
    tr.update(render(c, R, t), 0.0)
    noisy = cam + np.array([0.004, 0, 0])
    R2, t2 = look_at(noisy, [0, 0.12, 0])
    tr.update(render(c, R2, t2), 0.03)
    assert abs(tr.camera_position()[0] - 0.004) > 0.001        # jitter damped
    far = cam + np.array([0.08, 0.05, 0])
    R3, t3 = look_at(far, [0, 0.12, 0])
    for k in range(4):
        tr.update(render(c, R3, t3), 0.06 + 0.03 * k)
    assert np.linalg.norm(tr.camera_position() - far) < 0.01    # a real move is followed


def test_lost_then_hold():
    c = course('desk')
    tr = m.Tracker(c, K)
    cam = np.array([0.0, -0.30, 0.30])
    R, t = look_at(cam, [0, 0.12, 0])
    tr.update(render(c, R, t), 0.0)
    blank = np.full((H, W, 3), 100, np.uint8)
    assert tr.update(blank, 0.1) == 'holding'
    assert tr.update(blank, 1.0) == 'lost'


def test_gate_pass_counts_only_through_the_opening():
    g = m.Gate({'pos': [0, 0.5], 'yaw': 0, 'w': 0.2, 'h': 0.2})
    assert [g.check_pass(np.array([0, y, 0.1])) for y in (0.4, 0.45, 0.55)] == [False, False, True]
    g2 = m.Gate({'pos': [0, 0.5], 'yaw': 0, 'w': 0.2, 'h': 0.2})
    assert not any(g2.check_pass(np.array([0.5, y, 0.1])) for y in (0.4, 0.6))     # beside it
    g3 = m.Gate({'pos': [0, 0.5], 'yaw': 0, 'w': 0.2, 'h': 0.2, 'z0': 0.3})
    assert not any(g3.check_pass(np.array([0, y, 0.1])) for y in (0.4, 0.6))       # under a raised gate
    assert any(g3.check_pass(np.array([0, y, 0.4])) for y in (0.4, 0.6))


def test_lap_through_all_gates_in_session():
    c = course('desk')
    s = m.Session(c, m.Tracker(c, K))
    # camera flies along y at gate height, past the marker, through the gate openings
    path = []
    for g in c.gates:
        mid = g.c + np.array([0, 0, g.h / 2])
        path += [mid - g.n * 0.05, mid + g.n * 0.05]
    for i, p in enumerate(path):
        s.tracker.pose = look_at(p, p + np.array([0, 1.0, -0.2]))   # pose given (marker may be out of view)
        s.tracker.pose_t = i * 0.03
        gate = s.course.gates[s.next_gate()] if s.next_gate() is not None else None
        if gate is not None and gate.check_pass(s.tracker.camera_position()) and s.next_gate() is None:
            s.laps.append(1.0)
    assert all(g.passed for g in c.gates)


def test_editor_add_turn_move_save_and_reload(tmp_path):
    c = course('desk')
    tr = m.Tracker(c, K)
    cam = np.array([0.0, -0.45, 0.25])
    R, t = look_at(cam, [0, 0.25, 0])
    assert tr.update(render(c, R, t), 0.0) == 'tracking'
    path = tmp_path / 'my.json'
    s = m.Session(c, tr, path, edit=True)
    n0 = len(c.gates)
    s.key(ord('g'))
    assert len(c.gates) == n0 + 1
    added = c.gates[-1].spec
    assert abs(added['pos'][0]) < 0.02 and 0.2 < added['pos'][1] < 0.3          # where the camera looks
    s.key(ord(']'))
    s.key(ord('i'))
    s.key(ord('o'))
    s.key(ord('='))
    assert added['yaw'] == 15 and added['z0'] == 0.05 and added['w'] > 0.16
    s.key(ord('x'))
    assert len(c.gates) == n0
    s.key(ord('g'))
    s.key(ord('s'))
    again = m.Course.load(path)
    assert len(again.gates) == n0 + 1
    assert again.data['markers'] == c.data['markers']


def test_print_markers(tmp_path):
    out = m.make_markers(course('room').data, tmp_path)
    assert [p.name for p, _ in out] == ['marker_0.png', 'marker_1.png', 'marker_2.png', 'marker_3.png']
    img = cv2.imread(str(out[1][0]), 0)
    d = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(m.ARUCO), cv2.aruco.DetectorParameters())
    assert d.detectMarkers(img)[1].ravel().tolist() == [1]


def test_full_frame_draws_without_errors(tmp_path):
    c = course('room')
    s = m.Session(c, m.Tracker(c, K))
    cam = np.array([0.75, -1.2, 1.3])
    R, t = look_at(cam, [0.75, 0.75, 0])
    out = m.to_goggles_frame(s.frame(render(c, R, t), 0.0))
    assert out.shape == (1080, 1920, 3)
    assert cv2.imwrite(str(tmp_path / 'room.jpg'), out)


def test_calibration_recovers_focal_length(tmp_path):
    sys.path.insert(0, str(ROOT / 'tools'))
    import calibrate as cal
    b = cal.board()
    img = b.generateImage((1400, 1000), marginSize=60)
    sq = cal.SQUARE_M
    # board image pixel -> board metres (generateImage keeps aspect inside the margin)
    bw, bh = cal.SQUARES[0] * sq, cal.SQUARES[1] * sq
    s = min((1400 - 120) / bw, (1000 - 120) / bh)
    ox, oy = (1400 - bw * s) / 2, (1000 - bh * s) / 2
    Kt = m.camera_matrix(W, H, 90)
    views = []
    rng = np.random.default_rng(1)
    for _ in range(14):
        rvec = rng.uniform(-0.45, 0.45, 3) * np.array([1, 1, 0.3])     # board in front, tilted
        Rb = cv2.Rodrigues(rvec)[0]
        tvec = -Rb @ np.array([bw / 2, bh / 2, 0]) + np.array([rng.uniform(-0.03, 0.03),
                                                               rng.uniform(-0.03, 0.03), rng.uniform(0.3, 0.4)])
        src = np.float32([[0, 0], [1400, 0], [1400, 1000], [0, 1000]])
        obj = np.array([[(x - ox) / s, (y - oy) / s, 0] for x, y in src])
        dst, _ = cv2.projectPoints(obj, rvec, tvec, Kt, None)
        Hm = cv2.getPerspectiveTransform(src, dst.reshape(4, 2).astype(np.float32))
        frame = cv2.warpPerspective(img, Hm, (W, H), borderValue=128)
        found = cal.detect(b, frame)
        if found is not None:
            views.append(found)
    assert len(views) >= 10
    rms, K2, _ = cal.calibrate(views, (W, H))
    assert rms < 1.0
    assert abs(K2[0, 0] - Kt[0, 0]) / Kt[0, 0] < 0.03
    cal.save(tmp_path / 'calib.json', K2, np.zeros(5), (W, H), rms)
    Kl, dist, size = m.load_calib(tmp_path / 'calib.json')
    assert size == (W, H) and np.allclose(Kl, K2)


def test_marker_cm_override_scales_one_marker_course():
    c = m.Course.load(None, 1.0, marker_cm=50)
    assert abs(c.data['markers'][0]['size'] - 0.5) < 1e-9 and abs(c.scale - 5.0) < 1e-9
    room = m.Course.load(str(ROOT / 'courses' / 'room.json'), 1.0, marker_cm=30)
    assert room.scale == 1.0 and all(abs(mk['size'] - 0.3) < 1e-9 for mk in room.data['markers'])


def test_big_marker_courses_pass():
    for name in ('big_oval', 'big_slalom', 'big_sprint', 'big_figure8', 'big_dive'):
        d = json.loads((ROOT / 'courses' / (name + '.json')).read_text())
        assert len(d['markers']) == 6 and all(mk['size'] == 0.5 for mk in d['markers'])
