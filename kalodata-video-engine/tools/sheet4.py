"""Review sheet over GROUPS: one tile per thing in the video, crispest member shown.

Ordered by the matched filter, which is the only measure whose high end means anything
(a crisp sparkle scores 180-1100, flat fabric under 30). It orders attention and nothing
else: every group at or above the ncc floor is on a sheet, including the ones the score
rates as nothing, because a score has been wrong about this corpus three times.

Label: `g<group> x<members> mf<score> d<drift>`. Judging a tile judges every chain in its
group, which is the point -- an espresso machine that threw 13 chains is one tile, and a
waistband sparkle that fragmented into 10 is also one tile, so the ten are accepted
together instead of five being painted and five left to flash.

Blue label = the group never moved; usually scene furniture, sometimes a mark on someone
standing still, so look at it later, never skip it.
"""
import json, os, sys
import cv2, numpy as np

TILE = 96
COLS = 10
PAD = 18
PAGE = 60


def drift_of(tr, g):
    xs = [p['x'] for j in g for p in tr[j]['pts']]
    ys = [p['y'] for j in g for p in tr[j]['pts']]
    return max(max(xs) - min(xs), max(ys) - min(ys))


def build(vid, groups_file, out_prefix, crops='crops2', sweep='sweep2'):
    gs = json.load(open(groups_file))[vid]
    tr = json.load(open(os.path.join(sweep, vid + '.json')))['tracks']
    z = np.load(os.path.join(crops, vid + '.npz'))
    cr, got = z['crops'], z['got']
    mfp = 'mf2.json' if crops == 'crops2' else 'mf_%s.json' % crops.split('_',1)[1]
    mf = json.load(open(mfp)).get(vid, {})
    pages = []
    for pg in range((len(gs) + PAGE - 1) // PAGE):
        chunk = list(enumerate(gs))[pg * PAGE:(pg + 1) * PAGE]
        rows = (len(chunk) + COLS - 1) // COLS
        sh = np.full((rows * (TILE + PAD) + PAD, COLS * (TILE + 4) + 8, 3), 32, np.uint8)
        for k, (gi, g) in enumerate(chunk):
            head = next((j for j in g if got[j]), None)
            if head is None:
                continue
            r, c = divmod(k, COLS)
            y, x = PAD + r * (TILE + PAD), 4 + c * (TILE + 4)
            sh[y:y + TILE, x:x + TILE] = cv2.resize(cr[head], (TILE, TILE),
                                                    interpolation=cv2.INTER_NEAREST)
            m = mf.get(str(head), 0)
            d = drift_of(tr, g)
            col = (120, 170, 255) if d < 6 else ((255, 255, 120) if m >= 100 else (150, 150, 150))
            cv2.putText(sh, 'g%d x%d mf%d d%d' % (gi, len(g), int(m), int(d)),
                        (x + 1, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.33, col, 1, cv2.LINE_AA)
        p = '%s_p%d.png' % (out_prefix, pg)
        cv2.imwrite(p, sh)
        pages.append(p)
    return pages


if __name__ == '__main__':
    for p in build(sys.argv[1], sys.argv[2], sys.argv[3]):
        print(p)
