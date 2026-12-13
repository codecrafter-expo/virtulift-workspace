"""Look at what the tracker decided to paint, before anything is painted.

A tracker that follows the mark for 700 frames and a tracker that slid onto a fold of
fabric and followed THAT for 700 frames produce the same summary line. The only
difference is visible, so sample the plan across its whole range and show the zoom at
each tracked position. Every tile should hold the mark. One that does not is the frame
where the track left it.
"""
import json
import sys

import cv2
import numpy as np

Z = 110
COLS = 10


def main(video, plan, out, n=40):
    p = json.load(open(plan))
    fr = sorted(int(k) for k in p['spots'])
    if not fr:
        print('EMPTY'); return
    pick = [fr[int(i * (len(fr) - 1) / max(1, n - 1))] for i in range(min(n, len(fr)))]
    pick = sorted(set(pick))
    want = {f: p['spots'][str(f)] for f in pick}
    cap = cv2.VideoCapture(video)
    tiles, fi = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in want:
            x, y = int(want[fi][0][0]), int(want[fi][0][1])
            h, w = img.shape[:2]
            r = 34
            x0, y0 = max(0, x - r), max(0, y - r)
            c = img[y0:min(h, y + r), x0:min(w, x + r)]
            if c.size:
                tiles.append((fi, cv2.resize(c, (Z, Z), interpolation=cv2.INTER_NEAREST)))
        fi += 1
    cap.release()
    rows = (len(tiles) + COLS - 1) // COLS
    sh = np.full((rows * (Z + 16) + 8, COLS * (Z + 3) + 6, 3), 30, np.uint8)
    for k, (f, t) in enumerate(tiles):
        r, c = divmod(k, COLS)
        y, x = 16 + r * (Z + 16), 3 + c * (Z + 3)
        sh[y:y + Z, x:x + Z] = t
        cv2.putText(sh, 'f%d' % f, (x + 2, y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (255, 255, 120), 1, cv2.LINE_AA)
    cv2.imwrite(out, sh)
    print(len(tiles), 'tiles from', len(fr), 'planned frames')


main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 40)
