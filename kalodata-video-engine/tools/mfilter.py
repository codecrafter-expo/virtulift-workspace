"""Matched filter on band-passed crops, WITHOUT normalising by the crop's own contrast.

Every score tried before this one divided by local contrast, and that is exactly what
destroyed them: dividing it out makes a faint shading gradient on flat fabric score the
same as a bright mark. Normalised, fabric reached 0.97 where confirmed marks started at
0.80 -- useless. Band-pass first (kill shading, keep a 12-30 px sparkle), then correlate
against the confirmed marks WITHOUT the division, and flat fabric has nothing to give:
confirmed marks measure 183 and up, half of all other chains measure under 27.

It is still not a classifier. The top of the "other" range reaches 969, overlapping the
confirmed range completely -- partly because some of those others are real marks nobody
has looked at yet. Use it to ORDER the review, and to drop only the floor, where the
margin to the nearest confirmed mark is several fold.
"""
import json
import os

import cv2
import numpy as np

SIGMA = 4.0


def band(c):
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g - cv2.GaussianBlur(g, (0, 0), SIGMA)


def unit(c):
    t = band(c)
    t -= t.mean()
    n = np.linalg.norm(t)
    return None if n < 1e-6 else t / n


def bank(labels='labels_pos.json', crops='crops'):
    out = {}
    for vid, idxs in json.load(open(labels)).items():
        z = np.load(os.path.join(crops, vid + '.npz'))
        cr, got = z['crops'], z['got']
        v = [unit(cr[i]) for i in idxs if i < len(got) and got[i]]
        out[vid] = [t for t in v if t is not None]
    return out


def scorer(bk, exclude=None):
    """Leave-one-VIDEO-out when scoring a video that contributed exemplars."""
    B = np.stack([t for v, l in bk.items() if v != exclude for t in l])
    Bf = B.reshape(len(B), -1)

    def f(c):
        q = band(c)
        q -= q.mean()
        return float(np.abs(Bf @ q.reshape(-1)).max())
    return f
