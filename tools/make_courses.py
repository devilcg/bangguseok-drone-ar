"""Generate the built-in course set. Gates are placed along a path and face the direction of travel."""
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import mr_gates as m

DESK = [{"id": 0, "size": 0.10, "pos": [0, 0, 0], "plane": "floor", "yaw": 0}]
WALL = [{"id": 0, "size": 0.10, "pos": [0, 0, 0.12], "plane": "wall", "yaw": 0}]
ROOM = [{"id": i, "size": 0.2, "pos": [(i % 2) * 1.5, (i // 2) * 1.5, 0], "plane": "floor", "yaw": 0} for i in range(4)]

def gates_on(points, size, z=None, closed=False):
    """points: [(x, y)] or [(x, y, z0)] in flight order; yaw from the path tangent."""
    out = []
    n = len(points)
    for i, p in enumerate(points):
        a = points[i - 1] if (i > 0 or closed) else p
        b = points[(i + 1) % n] if (i < n - 1 or closed) else p
        dx, dy = b[0] - a[0], b[1] - a[1]
        yaw = round(math.degrees(math.atan2(-dx, dy))) % 360
        g = {"pos": [round(p[0], 3), round(p[1], 3)], "yaw": yaw, "w": size, "h": size}
        z0 = p[2] if len(p) > 2 else z
        if z0:
            g["z0"] = round(z0, 3)
        out.append(g)
    return out

C = []
def add(key, title, level, note, markers, gates):
    C.append({"name": key, "title": title, "level": level, "note": note, "markers": markers, "gates": gates})

ds = 0.16
# ---- desk (marker 0 flat, 10 cm) ----
add("desk", "책상 기본", "입문", "마커 0번(10cm)을 책상에 눕혀 두기. 앞으로 쭉 4개", DESK,
    gates_on([(0, 0.08), (0.18, 0.5), (-0.1, 0.8), (0.1, 1.1)], ds))
add("desk_slalom", "책상 슬라롬", "초급", "좌우로 흔들며 6개. 마커 0번을 책상에 눕혀서", DESK,
    gates_on([(0.12 * (-1) ** i, 0.15 + 0.2 * i) for i in range(6)], ds))
add("desk_figure8", "책상 8자", "중급", "마커를 가운데 두고 8자로 한 바퀴", DESK,
    gates_on([(0.4 * math.sin(t), 0.55 + 0.3 * math.sin(2 * t)) for t in np.linspace(math.pi / 12, 2 * math.pi + math.pi / 12, 12, endpoint=False)], 0.14, closed=True))
add("desk_stairs", "책상 계단", "중급", "게이트가 한 칸씩 높아진다. 카메라를 들어 올리며 통과", DESK,
    gates_on([(0, 0.15 + 0.18 * i, 0.04 * i) for i in range(6)], ds))
add("desk_spiral", "책상 나선", "상급", "마커를 중심으로 바깥으로 도는 나선", DESK,
    gates_on([((0.12 + 0.05 * i) * math.sin(i * 1.0), (0.12 + 0.05 * i) * math.cos(i * 1.0) + 0.05) for i in range(1, 9)], 0.14))
add("desk_tunnel", "책상 터널", "초급", "가까이 붙은 게이트 5개를 일직선으로 쭉", DESK,
    gates_on([(0, 0.2 + 0.11 * i) for i in range(5)], 0.18))
# ---- wall (marker 0 upright) ----
add("desk_wall", "세운 마커 기본", "입문", "마커 0번(10cm)을 세워서 (폰 화면, 벽, 모니터). 게이트는 카메라 쪽에 선다", WALL,
    gates_on([(0, -0.15), (0.15, -0.45), (-0.12, -0.75)], ds))
add("wall_zigzag", "세운 마커 지그재그", "초급", "마커를 향해 지그재그로 다가가기", WALL,
    gates_on([(0.14 * (-1) ** i, -0.95 + 0.17 * i) for i in range(5)][::1], ds))
add("wall_ladder", "세운 마커 사다리", "중급", "마커 쪽으로 다가가며 높이가 오르내린다", WALL,
    gates_on([(0, -0.9 + 0.15 * i, [0, 0.05, 0.1, 0.05, 0, 0.05][i]) for i in range(6)], ds))
# ---- room (4 markers 20 cm, 1.5 m square) ----
rs = 0.5
add("room", "방 기본", "입문", "20cm 마커 4장을 바닥에 1.5m 간격 사각형으로 (0 출발, 1 오른쪽, 2 앞, 3 오른쪽 앞)", ROOM,
    [{"pos": [0.75, 0.6], "yaw": 0, "w": 0.5, "h": 0.5, "z0": 0.2}, {"pos": [1.6, 2.2], "yaw": 60, "w": 0.5, "h": 0.5, "z0": 0.3},
     {"pos": [0.6, 2.6], "yaw": 180, "w": 0.5, "h": 0.5, "z0": 0.4}, {"pos": [-0.3, 1.2], "yaw": 220, "w": 0.6, "h": 0.6, "z0": 0.2}])
add("room_oval", "방 타원 레이스", "초급", "마커 사각형 바깥을 타원으로 도는 레이스 트랙", ROOM,
    gates_on([(0.75 + 1.3 * math.sin(t), 0.75 - 1.2 * math.cos(t), 0.25) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], rs, closed=True))
add("room_slalom", "방 슬라롬", "초급", "앞으로 가며 좌우 슬라롬 6개", ROOM,
    gates_on([(0.75 + 0.55 * (-1) ** i, -0.3 + 0.55 * i, 0.2) for i in range(6)], rs))
add("room_figure8", "방 8자", "중급", "마커 사각형 위로 8자 비행", ROOM,
    gates_on([(0.75 + 1.4 * math.sin(t), 0.75 + 1.0 * math.sin(2 * t), 0.3) for t in np.linspace(math.pi / 12, 2 * math.pi + math.pi / 12, 12, endpoint=False)], 0.45, closed=True))
add("room_climb", "방 나선 상승", "중급", "사각형을 두 바퀴 돌며 점점 높아진다", ROOM,
    gates_on([(0.75 + (1.25 - 0.06 * k) * math.sin(t), 0.75 - (1.25 - 0.06 * k) * math.cos(t), 0.15 + 0.06 * k) for k, t in enumerate(np.linspace(0, 4 * math.pi, 12, endpoint=False))], rs))
add("room_dive", "방 다이브", "상급", "높은 게이트 다음 바로 바닥 게이트. 높낮이 연습", ROOM,
    gates_on([(0.75, -0.2, 0.2), (0.75, 0.5, 0.9), (0.75, 1.0, 0.1), (0.75, 1.6, 0.8), (0.75, 2.2, 0.15)], rs))
add("room_hairpin", "방 헤어핀", "상급", "앞으로 갔다가 180도 돌아오기를 두 번", ROOM,
    gates_on([(0.3, 0.0, 0.25), (0.3, 1.0, 0.25), (0.75, 2.1, 0.3), (1.2, 1.0, 0.25), (1.2, 0.0, 0.25), (0.75, -0.8, 0.3), (0.3, 0.5, 0.2)], rs))
add("room_chicane", "방 시케인", "중급", "짧은 간격으로 꺾이는 S자 4연속", ROOM,
    gates_on([(0.75 + 0.35 * math.sin(i * 1.3), -0.2 + 0.5 * i, 0.25) for i in range(6)], rs))

# ---- checks: no overlap, every gate passable in order along the path ----
def fly_check(c):
    course = m.Course(c)
    gs = course.gates
    for i in range(len(gs)):
        for j in range(i + 1, len(gs)):
            if np.linalg.norm(gs[i].c[:2] - gs[j].c[:2]) < 0.5 * gs[i].w and abs(gs[i].c[2] - gs[j].c[2]) < gs[i].h:
                return 'overlap %d %d' % (i + 1, j + 1)
    pts = []
    for g in gs:
        mid = g.c + np.array([0, 0, g.h / 2])
        pts += [mid - g.n * 0.03, mid + g.n * 0.03]
    for a, b in zip(pts, pts[1:]):
        for s in np.linspace(0, 1, 40):
            p = a + (b - a) * s
            nxt = next((g for g in gs if not g.passed), None)
            if nxt is None:
                break
            nxt.check_pass(p)
    left = [i + 1 for i, g in enumerate(gs) if not g.passed]
    return 'not passed %s' % left if left else 'ok'

out = Path(__file__).resolve().parents[1] / 'courses'
for c in C:
    r = fly_check(c)
    print('%-15s %-3s %2d gates  %s' % (c['name'], c['level'], len(c['gates']), r))
    (out / (c['name'] + '.json')).write_text(json.dumps(c, ensure_ascii=False, indent=1))
(out / 'index.json').write_text(json.dumps([c['name'] for c in C], ensure_ascii=False))
