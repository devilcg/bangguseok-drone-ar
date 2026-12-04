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
# big markers for fast analog flying: six 50 cm markers, 2 columns x 3 rows, 1.2 m apart
BIG = [{"id": i, "size": 0.5, "pos": [(i % 2) * 1.2, (i // 2) * 1.2, 0], "plane": "floor", "yaw": 0} for i in range(6)]
BIG_NOTE = "Six 50 cm markers on the floor, 2 columns x 3 rows, 1.2 m apart (0-1 front, 2-3 middle, 4-5 back). "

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
add("desk", "Desk basic", "Beginner", "Lay marker 0 (10 cm) flat on the desk. 4 gates straight ahead", DESK,
    gates_on([(0, 0.08), (0.18, 0.5), (-0.1, 0.8), (0.1, 1.1)], ds))
add("desk_slalom", "Desk slalom", "Easy", "6 gates weaving left and right. Marker 0 flat on the desk", DESK,
    gates_on([(0.12 * (-1) ** i, 0.15 + 0.2 * i) for i in range(6)], ds))
add("desk_figure8", "Desk figure-8", "Medium", "One figure-8 lap around the marker", DESK,
    gates_on([(0.4 * math.sin(t), 0.55 + 0.3 * math.sin(2 * t)) for t in np.linspace(math.pi / 12, 2 * math.pi + math.pi / 12, 12, endpoint=False)], 0.14, closed=True))
add("desk_stairs", "Desk stairs", "Medium", "Each gate is one step higher. Lift the camera as you go", DESK,
    gates_on([(0, 0.15 + 0.18 * i, 0.04 * i) for i in range(6)], ds))
add("desk_spiral", "Desk spiral", "Hard", "A spiral winding outward around the marker", DESK,
    gates_on([((0.12 + 0.05 * i) * math.sin(i * 1.0), (0.12 + 0.05 * i) * math.cos(i * 1.0) + 0.05) for i in range(1, 9)], 0.14))
add("desk_tunnel", "Desk tunnel", "Easy", "5 close gates in a straight line", DESK,
    gates_on([(0, 0.2 + 0.11 * i) for i in range(5)], 0.18))
# ---- wall (marker 0 upright) ----
add("desk_wall", "Upright marker basic", "Beginner", "Stand marker 0 (10 cm) upright (phone screen, wall, monitor). Gates stand toward the camera", WALL,
    gates_on([(0, -0.15), (0.15, -0.45), (-0.12, -0.75)], ds))
add("wall_zigzag", "Upright marker zigzag", "Easy", "Zigzag toward the marker", WALL,
    gates_on([(0.14 * (-1) ** i, -0.95 + 0.17 * i) for i in range(5)][::1], ds))
add("wall_ladder", "Upright marker ladder", "Medium", "Height goes up and down as you approach the marker", WALL,
    gates_on([(0, -0.9 + 0.15 * i, [0, 0.05, 0.1, 0.05, 0, 0.05][i]) for i in range(6)], ds))
# ---- room (4 markers 20 cm, 1.5 m square) ----
rs = 0.5
add("room", "Room basic", "Beginner", "Four 20 cm markers on the floor in a 1.5 m square (0 start, 1 right, 2 ahead, 3 right-ahead)", ROOM,
    [{"pos": [0.75, 0.6], "yaw": 0, "w": 0.5, "h": 0.5, "z0": 0.2}, {"pos": [1.6, 2.2], "yaw": 60, "w": 0.5, "h": 0.5, "z0": 0.3},
     {"pos": [0.6, 2.6], "yaw": 180, "w": 0.5, "h": 0.5, "z0": 0.4}, {"pos": [-0.3, 1.2], "yaw": 220, "w": 0.6, "h": 0.6, "z0": 0.2}])
add("room_oval", "Room oval race", "Easy", "An oval race track around the marker square", ROOM,
    gates_on([(0.75 + 1.3 * math.sin(t), 0.75 - 1.2 * math.cos(t), 0.25) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], rs, closed=True))
add("room_slalom", "Room slalom", "Easy", "6 slalom gates going forward", ROOM,
    gates_on([(0.75 + 0.55 * (-1) ** i, -0.3 + 0.55 * i, 0.2) for i in range(6)], rs))
add("room_figure8", "Room figure-8", "Medium", "Figure-8 over the marker square", ROOM,
    gates_on([(0.75 + 1.4 * math.sin(t), 0.75 + 1.0 * math.sin(2 * t), 0.3) for t in np.linspace(math.pi / 12, 2 * math.pi + math.pi / 12, 12, endpoint=False)], 0.45, closed=True))
add("room_climb", "Room spiral climb", "Medium", "Two laps of the square, climbing as you go", ROOM,
    gates_on([(0.75 + (1.25 - 0.06 * k) * math.sin(t), 0.75 - (1.25 - 0.06 * k) * math.cos(t), 0.15 + 0.06 * k) for k, t in enumerate(np.linspace(0, 4 * math.pi, 12, endpoint=False))], rs))
add("room_dive", "Room dive", "Hard", "A high gate, then straight down to a floor gate. Altitude practice", ROOM,
    gates_on([(0.75, -0.2, 0.2), (0.75, 0.5, 0.9), (0.75, 1.0, 0.1), (0.75, 1.6, 0.8), (0.75, 2.2, 0.15)], rs))
add("room_hairpin", "Room hairpin", "Hard", "Out and back with a 180° turn, twice", ROOM,
    gates_on([(0.3, 0.0, 0.25), (0.3, 1.0, 0.25), (0.75, 2.1, 0.3), (1.2, 1.0, 0.25), (1.2, 0.0, 0.25), (0.75, -0.8, 0.3), (0.3, 0.5, 0.2)], rs))
add("room_chicane", "Room chicane", "Medium", "Four tight S-bends in a row", ROOM,
    gates_on([(0.75 + 0.35 * math.sin(i * 1.3), -0.2 + 0.5 * i, 0.25) for i in range(6)], rs))

# ---- big markers (6 x 50 cm, 1.2 m grid) for fast analog flying ----
bs = 0.6
cx, cy = 0.6, 1.2
add("big_oval", "Big oval", "Beginner", BIG_NOTE + "An easy oval around the markers", BIG,
    gates_on([(cx + 1.7 * math.sin(t), cy - 2.3 * math.cos(t), 0.3) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)], bs, closed=True))
add("big_slalom", "Big slalom", "Easy", BIG_NOTE + "7 gates weaving up the marker strip", BIG,
    gates_on([(cx + 0.9 * (-1) ** i, -0.6 + 0.6 * i, 0.3) for i in range(7)], bs))
add("big_sprint", "Big sprint", "Medium", BIG_NOTE + "Long straights and wide gates: fly fast", BIG,
    gates_on([(cx - 1.6, -0.2, 0.35), (cx - 1.6, 1.2, 0.35), (cx - 1.6, 2.6, 0.35), (cx, 3.8, 0.4),
              (cx + 1.6, 2.6, 0.35), (cx + 1.6, 1.2, 0.35), (cx + 1.6, -0.2, 0.35), (cx, -1.4, 0.4)], 0.7, closed=True))
add("big_figure8", "Big figure-8", "Medium", BIG_NOTE + "A long figure-8 over the whole grid", BIG,
    gates_on([(cx + 1.2 * math.sin(2 * t), cy + 2.4 * math.sin(t), 0.35) for t in np.linspace(math.pi / 10, 2 * math.pi + math.pi / 10, 10, endpoint=False)], 0.55, closed=True))
add("big_dive", "Big dive", "Hard", BIG_NOTE + "Oval with high and low gates in turn", BIG,
    gates_on([(cx + 1.7 * math.sin(t), cy - 2.3 * math.cos(t), (1.0 if k % 2 else 0.15)) for k, t in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False))], bs, closed=True))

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
