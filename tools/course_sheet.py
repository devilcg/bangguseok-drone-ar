"""Top-down preview of every course in courses/index.json -> docs/courses.png

    python tools/course_sheet.py
Gate colours: magenta on the floor, blue raised up to 50 cm, yellow higher. White squares are markers.
"""
import json
import math
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LEVEL = {'Beginner': 'start', 'Easy': 'easy', 'Medium': 'mid', 'Hard': 'hard',
         '입문': 'start', '초급': 'easy', '중급': 'mid', '상급': 'hard'}


def cell(c, name, S=360):
    pts = [g['pos'] for g in c['gates']] + [m['pos'][:2] for m in c['markers']]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = 0.25 * max(max(xs) - min(xs), max(ys) - min(ys), 0.4)
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    img = np.full((S + 70, S, 3), (38, 16, 11), np.uint8)
    k = S / max(x1 - x0, y1 - y0)

    def P(x, y):
        return int((x - x0) * k + (S - (x1 - x0) * k) / 2), int(S - ((y - y0) * k + (S - (y1 - y0) * k) / 2))
    for m in c['markers']:
        cx, cy = P(*m['pos'][:2])
        r = max(4, int(m['size'] / 2 * k))
        cv2.rectangle(img, (cx - r, cy - r), (cx + r, cy + r), (255, 255, 255), -1)
        cv2.rectangle(img, (cx - r + 2, cy - r + 2), (cx + r - 2, cy + r - 2), (0, 0, 0), -1)
    cv2.polylines(img, [np.array([P(*g['pos']) for g in c['gates']])], False, (90, 90, 140), 1, cv2.LINE_AA)
    for i, g in enumerate(c['gates']):
        a = math.radians(g.get('yaw', 0))
        u = np.array([math.cos(a), math.sin(a)]) * g['w'] / 2
        z = g.get('z0', 0)
        col = (180, 40, 230) if z < 0.05 else (255, 160, 60) if z < 0.5 else (0, 215, 255)
        cv2.line(img, P(*(np.array(g['pos']) - u)), P(*(np.array(g['pos']) + u)), col, 5, cv2.LINE_AA)
        q = P(*g['pos'])
        cv2.putText(img, str(i + 1), (q[0] + 6, q[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 255), 1, cv2.LINE_AA)
    cv2.putText(img, name, (10, S + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, '%s  %d gates' % (LEVEL.get(c.get('level'), ''), len(c['gates'])), (10, S + 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (170, 170, 220), 1, cv2.LINE_AA)
    return cv2.copyMakeBorder(img, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(25, 10, 6))


def main(cols=6):
    names = json.loads((ROOT / 'courses' / 'index.json').read_text(encoding='utf-8'))
    cells = [cell(json.loads((ROOT / 'courses' / (n + '.json')).read_text(encoding='utf-8')), n) for n in names]
    while len(cells) % cols:
        cells.append(np.full_like(cells[0], (25, 10, 6)))
    sheet = np.vstack([np.hstack(cells[r:r + cols]) for r in range(0, len(cells), cols)])
    cv2.imwrite(str(ROOT / 'docs' / 'courses.png'), sheet)
    print('wrote docs/courses.png (%d courses)' % len(names))


if __name__ == '__main__':
    main()
