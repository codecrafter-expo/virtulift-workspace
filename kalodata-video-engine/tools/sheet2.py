"""One sheet per video showing EVERY chain, built from the stored crops.

No cutoff and no ranking cleverness: three separate scores have now failed to separate a
mark from fabric on this corpus -- the drawn template (fabric 0.78 vs a real glyph 0.69),
local contrast, and nearest-neighbour against the 52 marks already confirmed by eye
(fabric reaches 0.97 where the confirmed marks start at 0.80). A real glyph has been found
at rank 17. So the sheet shows all of them and a person decides.

Tiles are ordered by score only so the eye starts where marks are densest, never to cut.
The index on each tile is the chain number in sweep/<id>.json, which is what the painter
takes.
"""
import json
import os
import sys

import cv2
import numpy as np

TILE = 96
COLS = 10
PAD = 16


def build(vid, out):
    z = np.load('crops/' + vid + '.npz')
    cr, got = z['crops'], z['got']
    fe = json.load(open('feats/' + vid + '.json'))
    idx = [j for j in range(len(got)) if got[j]]
    idx.sort(key=lambda j: -fe.get(str(j), {}).get('ncc', 0))
    rows = (len(idx) + COLS - 1) // COLS
    H = rows * (TILE + PAD) + PAD
    W = COLS * (TILE + 4) + 8
    sh = np.full((H, W, 3), 32, np.uint8)
    for k, j in enumerate(idx):
        r, c = divmod(k, COLS)
        y = PAD + r * (TILE + PAD)
        x = 4 + c * (TILE + 4)
        t = cv2.resize(cr[j], (TILE, TILE), interpolation=cv2.INTER_NEAREST)
        sh[y:y + TILE, x:x + TILE] = t
        f = fe.get(str(j), {})
        lbl = '%d  %.2f' % (j, f.get('ncc', 0))
        cv2.putText(sh, lbl, (x + 1, y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38,
                    (255, 255, 120), 1, cv2.LINE_AA)
    cv2.imwrite(out, sh)
    return len(idx)


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]))
