"""Measure what a chain looks like, so the review can be ordered by something real.

The template score on its own does not separate a mark from fabric: plain magenta fabric
scores 0.78 on this template and a real glyph sometimes scores 0.69. Score is a filter for
"worth measuring", never a judgement. These features are what a person is actually looking
at when they call a tile a mark or not:

  contrast   how far the core stands out of the fabric around it, in local sigma. Print on
             cloth is a few sigma above its surround. Flat fabric is near zero by
             construction -- the score came from a shading gradient, not from a mark.
  core       how many pixels in the core are that bright. A mark has a body; a shading
             gradient has none, and a single hot pixel is sensor noise.
  desat      the glyph is light grey-white print. Coloured fabric scoring high on the
             template is still coloured; this is the saturation drop of core vs surround.
  drift      how far the chain travels on screen. A mark on a garment moves with the body.
             A thing that holds one screen position across a shot while she moves is in
             the room, not on her -- that is how the wall fixture on 7644325713151135006
             was caught. Low drift is a REASON TO LOOK, never a reason to erase.

Nothing here gates. The output orders the review sheets.
"""
import json
import os
import sys

import cv2
import numpy as np


def feats(img, x, y, scale):
    h, w = img.shape[:2]
    r = max(6, int(11 * scale))               # core radius, from the matched scale
    R = r * 3                                  # surround
    x0, x1 = max(0, x - R), min(w, x + R + 1)
    y0, y1 = max(0, y - R), min(h, y + R + 1)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    pat = img[y0:y1, x0:x1]
    g = cv2.cvtColor(pat, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(pat, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1].astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    rad = np.hypot(xx - x, yy - y)
    core = rad <= r
    ring = (rad > r * 1.6) & (rad <= R)
    if core.sum() < 6 or ring.sum() < 30:
        return None
    bg = float(np.median(g[ring]))
    sd = float(np.std(g[ring])) + 1e-3
    pk = float(np.percentile(g[core], 97))
    contrast = (pk - bg) / sd
    hot = int(((g > bg + 2.0 * sd) & core).sum())
    desat = float(np.median(sat[ring]) - np.median(sat[core]))
    return {'contrast': round(contrast, 2), 'core': hot,
            'desat': round(desat, 1), 'bg': round(bg, 1), 'sd': round(sd, 2)}


def run(vid, sweep_dir, vdir, out_dir):
    sp = os.path.join(sweep_dir, vid + '.json')
    d = json.load(open(sp))
    want = {}
    for j, ch in enumerate(d['tracks']):
        pk = max(ch['pts'], key=lambda p: p['ncc'])
        want.setdefault(pk['f'], []).append((j, pk))
    cap = cv2.VideoCapture(os.path.join(vdir, vid + '.mp4'))
    res = {}
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in want:
            for j, pk in want[fi]:
                f = feats(img, pk['x'], pk['y'], pk.get('scale', 1.0))
                if f:
                    res[j] = f
        fi += 1
    cap.release()
    for j, ch in enumerate(d['tracks']):
        xs = [p['x'] for p in ch['pts']]
        ys = [p['y'] for p in ch['pts']]
        drift = ((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2) ** 0.5
        r = res.setdefault(j, {})
        r.update({'ncc': round(ch['ncc_max'], 3), 'n': ch['n'],
                  'f0': ch['f0'], 'f1': ch['f1'], 'drift': round(drift, 1),
                  'peak_f': max(ch['pts'], key=lambda p: p['ncc'])['f']})
    json.dump(res, open(os.path.join(out_dir, vid + '.json'), 'w'))
    return vid, len(res)


if __name__ == '__main__':
    os.makedirs(sys.argv[4] if len(sys.argv) > 4 else 'feats', exist_ok=True)
    print(*run(sys.argv[1], sys.argv[2], sys.argv[3],
               sys.argv[4] if len(sys.argv) > 4 else 'feats'))
