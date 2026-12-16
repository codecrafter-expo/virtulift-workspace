"""Show a chain where it lives: the whole frame, boxed, beside a zoom.

A crop tile answers "what shape is this" and nothing else. It cannot tell you that the
white blob is a lamp behind her, or that the thing holding still on screen while she walks
is screwed to the wall. Both of those shipped as erasures on clean fabric before anyone
looked at a full frame. Judge ambiguous chains here, not on the tile.
"""
import json
import os
import sys

import cv2
import numpy as np
from srcvid import video_path

SH = 300          # height of the full-frame panel
ZW = 220          # zoom panel is square, this wide


def build(vid, chains, out, vdir='../videos', sdir='sweep'):
    d = json.load(open(sdir + '/' + vid + '.json'))
    want = {}
    for j in chains:
        pk = max(d['tracks'][j]['pts'], key=lambda p: p['ncc'])
        want.setdefault(pk['f'], []).append((j, pk))
    cap = cv2.VideoCapture(video_path(vid))
    panes, fi = {}, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in want:
            for j, pk in want[fi]:
                h, w = img.shape[:2]
                s = SH / float(h)
                small = cv2.resize(img, (int(w * s), SH))
                x, y = int(pk['x'] * s), int(pk['y'] * s)
                cv2.rectangle(small, (x - 9, y - 9), (x + 9, y + 9), (0, 0, 255), 2)
                r = 40
                x0, y0 = max(0, pk['x'] - r), max(0, pk['y'] - r)
                zm = img[y0:min(h, pk['y'] + r), x0:min(w, pk['x'] + r)]
                zm = cv2.resize(zm, (ZW, ZW), interpolation=cv2.INTER_NEAREST)
                pane = np.full((SH + 22, small.shape[1] + ZW + 6, 3), 32, np.uint8)
                pane[22:, :small.shape[1]] = small
                pane[22:22 + ZW, small.shape[1] + 6:] = zm
                cv2.putText(pane, 'chain %d  f%d  ncc %.2f' % (j, fi, pk['ncc']),
                            (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 120), 1,
                            cv2.LINE_AA)
                panes[j] = pane
        fi += 1
    cap.release()
    if not panes:
        return 0
    order = [j for j in chains if j in panes]
    wmax = max(panes[j].shape[1] for j in order)
    cols = 2
    rows = (len(order) + cols - 1) // cols
    ph = panes[order[0]].shape[0]
    sheet = np.full((rows * (ph + 6), cols * (wmax + 6), 3), 20, np.uint8)
    for k, j in enumerate(order):
        r, c = divmod(k, cols)
        p = panes[j]
        sheet[r * (ph + 6):r * (ph + 6) + p.shape[0],
              c * (wmax + 6):c * (wmax + 6) + p.shape[1]] = p
    cv2.imwrite(out, sheet)
    return len(order)


if __name__ == '__main__':
    print(build(sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3],
                sys.argv[4] if len(sys.argv) > 4 else '../videos',
                sys.argv[5] if len(sys.argv) > 5 else 'sweep'))
