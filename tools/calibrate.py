"""Camera calibration with a ChArUco board -> calib.json for mr_gates.py --calib.

FPV cameras have wide lenses; without calibration the virtual gates slide against the real floor
toward the edges of the picture. Do this once per camera (and per receiver resolution).

    python tools/calibrate.py --print-board          # charuco_board.png: print on A4, glue flat
    python tools/calibrate.py --camera 1             # show the board from many angles
        space = keep this view (needs 12+), c = calibrate and save calib.json, q = quit

The board uses its own marker set (5x5), so it never mixes with the course markers (4x4).
"""
import argparse
import json
from pathlib import Path

import cv2

SQUARES = (7, 5)              # columns, rows
SQUARE_M = 0.035              # printed square size on A4 (measure yours and pass --square)
MARKER_RATIO = 0.75
DICT = cv2.aruco.DICT_5X5_100
MIN_VIEWS = 12


def board(square=SQUARE_M):
    return cv2.aruco.CharucoBoard(SQUARES, square, square * MARKER_RATIO, cv2.aruco.getPredefinedDictionary(DICT))


def print_board(path='charuco_board.png'):
    img = board().generateImage((2480, 1754), marginSize=120)   # A4 landscape at 300 dpi
    cv2.imwrite(path, img)
    return path


def detect(b, gray):
    """(object points, image points) of the board corners seen in one picture, or None."""
    corners, ids, _, _ = cv2.aruco.CharucoDetector(b).detectBoard(gray)
    if ids is None or len(ids) < 8:
        return None
    obj, img = b.matchImagePoints(corners, ids)
    return obj, img


def calibrate(views, size):
    obj = [v[0] for v in views]
    img = [v[1] for v in views]
    rms, K, dist, _, _ = cv2.calibrateCamera(obj, img, size, None, None)
    return rms, K, dist


def save(path, K, dist, size, rms):
    Path(path).write_text(json.dumps({'K': K.tolist(), 'dist': dist.ravel().tolist(),
                                      'size': list(size), 'rms_px': round(float(rms), 3)}, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--camera', type=int, default=0)
    ap.add_argument('--square', type=float, default=SQUARE_M, help='measured printed square size, metres')
    ap.add_argument('--out', default='calib.json')
    ap.add_argument('--print-board', action='store_true')
    args = ap.parse_args()
    if args.print_board:
        print('wrote', print_board(), '- print on A4 at 100%, then measure one square and pass --square')
        return
    b = board(args.square)
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit('Camera %d did not open.' % args.camera)
    views, size = [], None
    while True:
        ok, frame = cap.read()
        if not ok:
            continue
        size = (frame.shape[1], frame.shape[0])
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        found = detect(b, gray)
        show = frame.copy()
        if found is not None:
            for p in found[1].reshape(-1, 2):
                cv2.circle(show, tuple(int(v) for v in p), 4, (0, 255, 0), -1)
        cv2.putText(show, 'views %d/%d  space=keep  c=calibrate  q=quit' % (len(views), MIN_VIEWS), (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.imshow('calibrate', show)
        k = cv2.waitKey(1) & 0xFF
        if k == ord('q'):
            break
        if k == ord(' ') and found is not None:
            views.append(found)
        if k == ord('c'):
            if len(views) < MIN_VIEWS:
                print('need %d views, have %d' % (MIN_VIEWS, len(views)))
                continue
            rms, K, dist = calibrate(views, size)
            save(args.out, K, dist, size, rms)
            print('saved %s  (reprojection error %.2f px; under 1 px is good)' % (args.out, rms))
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
