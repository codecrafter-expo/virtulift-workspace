"""Review sheet: every chain, ordered by the matched filter, with the floor marked.

Movers first, then by the band-passed matched filter. Both orderings earn their place:

  * mf is the only measure so far whose LOW end is trustworthy -- every one of the 52
    confirmed marks scores 183 or more, and half of all chains score under 27.
  * drift settles most of the rest outright. A chain that holds one screen position for
    hundreds of frames while she moves is a burned-in caption, a locker, an espresso
    machine or a table edge; it is never a mark on a garment. On 7700669894278352142
    thirty-odd chains sit at exactly y=680 in a row across the frame -- a caption bar --
    and on 7602778787457158430 nine chains sit at exactly (134,996) for the whole video.
    A mark on the body drifts 130-375 px as she turns.

Low drift is a reason to look later, never a reason to skip: a mark can hold still when
she does. Tiles below the mf floor line are printed too -- a score has been wrong about
this corpus three times already. d is drift in px, mf the matched filter, t the old
template score, and the leading number is the chain index in sweep/<id>.json, which is
what the painter takes.
"""
import json
import sys

import cv2
import numpy as np

TILE = 96
COLS = 10
PAD = 18
FLOOR = 50.0


def build(vid, out):
    z = np.load('crops/' + vid + '.npz')
    cr, got = z['crops'], z['got']
    mf = json.load(open('mf.json'))[vid]
    fe = json.load(open('feats/' + vid + '.json'))
    idx = [j for j in range(len(got)) if got[j]]
    def drift(j):
        return fe.get(str(j), {}).get('drift', 0)
    idx.sort(key=lambda j: (drift(j) < 6.0, -mf.get(str(j), 0)))
    rows = (len(idx) + COLS - 1) // COLS
    sh = np.full((rows * (TILE + PAD) + PAD, COLS * (TILE + 4) + 8, 3), 32, np.uint8)
    first_below = None
    for k, j in enumerate(idx):
        r, c = divmod(k, COLS)
        y, x = PAD + r * (TILE + PAD), 4 + c * (TILE + 4)
        sh[y:y + TILE, x:x + TILE] = cv2.resize(cr[j], (TILE, TILE),
                                                interpolation=cv2.INTER_NEAREST)
        m = mf.get(str(j), 0)
        if first_below is None and m < FLOOR:
            first_below = r
        col = (255, 255, 120) if m >= FLOOR else (140, 140, 140)
        if drift(j) < 6.0:
            col = (120, 170, 255)
        cv2.putText(sh, '%d mf%d d%d' % (j, int(m), int(drift(j))),
                    (x + 1, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.35, col, 1, cv2.LINE_AA)
    if first_below is not None:
        yy = PAD + first_below * (TILE + PAD) - 9
        cv2.line(sh, (0, yy), (sh.shape[1], yy), (60, 60, 255), 1)
    cv2.imwrite(out, sh)
    return len(idx)


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]))
