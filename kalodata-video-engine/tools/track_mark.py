"""Follow a confirmed mark for as long as it is actually on screen, and emit a paint plan.

A chain ends where the DETECTOR's score dipped, which is not where the mark went away.
On 7602778787457158430 the sweep chained the hip sparkle for 19 frames of 1022 while she
has that hip to camera far longer; on 7600168647008587038 the chain covers 118 of 1389.
Painting only the chain leaves the mark bare on every frame around it -- which, played
back, is the logo flashing that keeps getting reported.

So: take a chain a person has confirmed, cut the mark out of its best frame, and track it
frame by frame outward in both directions. Two things make that work where the global
detector fails:

  * The template is THIS mark on THIS garment in THIS light, not a drawn sparkle. Across
    the corpus that distinction is everything -- a drawn template scores 0.78 on plain
    fabric and 0.69 on a real glyph.
  * The response needs BOTH shape and substance, and neither alone will do. Normalised
    correlation alone divides local contrast out, which is what made every earlier score
    blind -- it rates a faint shading gradient on flat fabric like a bright mark. Raw
    un-normalised response alone rewards energy, and the first build of this tracker
    proved how badly: on 7602778787457158430 it left the sparkle immediately and spent
    700 frames following the hem of her white top across the dark leggings, because a
    strong edge carries far more energy than a 20 px mark. So the score is the normalised
    shape match SCALED DOWN when the local band-pass energy falls short of the seed's.
    Flat fabric fails on energy; the hem fails on shape.

Tracking is local, so it is cheap: a small window around where the mark was last seen,
nudged by its velocity, instead of a full-frame match. It stops when the response stays
down for `--patience` frames, which is the mark turning away or being occluded, and the
plan simply has no spot there.

Backward tracking reads frames a forward decode has already passed, so pass one keeps a
deque of recent frames. The deque is HALF RESOLUTION -- 150 full-res colour frames is
most of a gigabyte, and the painter re-searches every position at full resolution anyway,
so half-res positions are a starting point, not the final answer.
"""
import argparse
import json
from collections import deque

import cv2
import numpy as np

SIG = 4.0


def band(g):
    return g - cv2.GaussianBlur(g, (0, 0), SIG)


def tpl_of(g, x, y, r):
    h, w = g.shape
    x0, y0 = max(0, x - r), max(0, y - r)
    p = band(g[y0:min(h, y + r + 1), x0:min(w, x + r + 1)].astype(np.float32))
    p -= p.mean()
    n = np.linalg.norm(p)
    return None if n < 1e-6 or min(p.shape) < 7 else p / n


def respond(g, t, cx, cy, win, e_seed=None):
    """Best (shape x substance) response within win px of (cx, cy).

    Returns (score, x, y, energy). score is the normalised shape match, scaled by how
    much of the seed's band-pass energy this window actually carries -- capped at 1, so
    a brighter-than-seed mark is not rewarded for being bright, only not punished.
    """
    h, w = g.shape
    k = t.shape[0]
    x0, y0 = max(0, cx - win - k // 2), max(0, cy - win - k // 2)
    x1, y1 = min(w, cx + win + k // 2 + 1), min(h, cy + win + k // 2 + 1)
    if x1 - x0 <= k or y1 - y0 <= k:
        return None
    reg = band(g[y0:y1, x0:x1].astype(np.float32))
    ncc = cv2.matchTemplate(reg, t, cv2.TM_CCOEFF_NORMED)
    # Exact sum of squares over each candidate window, via an integral image, so the
    # energy term lines up with the correlation term window for window.
    ii = cv2.integral(reg * reg, sdepth=cv2.CV_64F)
    e = (ii[k:k + ncc.shape[0], k:k + ncc.shape[1]] - ii[0:ncc.shape[0], k:k + ncc.shape[1]]
         - ii[k:k + ncc.shape[0], 0:ncc.shape[1]] + ii[0:ncc.shape[0], 0:ncc.shape[1]])
    e = np.sqrt(np.maximum(e, 0.0)).astype(np.float32)
    if e_seed is None:
        sc = ncc
    else:
        sc = ncc * np.minimum(1.0, e / max(e_seed, 1e-6))
    _, mv, _, ml = cv2.minMaxLoc(sc)
    return float(mv), x0 + ml[0] + k // 2, y0 + ml[1] + k // 2, float(e[ml[1], ml[0]])


class Track:
    """One confirmed mark, walked outward from its chain."""

    def __init__(self, g, pt, scale, win, frac, patience):
        self.r = max(7, int(13 * scale))
        self.t = tpl_of(g, pt[0], pt[1], self.r)
        self.seed = None
        self.win, self.frac, self.patience = win, frac, patience
        self.e_seed = None
        if self.t is not None:
            got = respond(g, self.t, pt[0], pt[1], 4)
            if got:
                self.e_seed = got[3]
                got = respond(g, self.t, pt[0], pt[1], 4, self.e_seed)
                self.seed = got[0] if got else None
        self.reset(pt)

    def reset(self, pt):
        self.x, self.y = pt
        self.vx = self.vy = 0.0
        self.miss = 0
        self.dead = self.t is None or self.seed is None

    def step(self, g):
        if self.dead:
            return None
        px, py = int(self.x + self.vx), int(self.y + self.vy)
        got = respond(g, self.t, px, py, self.win, self.e_seed)
        if got is None:
            self.dead = True
            return None
        v, nx, ny, _ = got
        # Keep FOLLOWING even on a frame that scores low, and only report the frames that
        # score. The first build froze the position whenever the score dipped, so a few
        # frames of motion blur left the track standing still while she kept moving; by
        # the time the mark was sharp again the window was nowhere near it and the track
        # died. On this video that cut it off after five frames, when the score traced
        # outward actually holds 0.6-0.95 for well over a hundred frames either side and
        # merely dips to 0.29 for two frames of blur. Painting through a dip is right: a
        # blurred mark is still the mark, and it is still on screen.
        self.vx, self.vy = 0.6 * (nx - self.x), 0.6 * (ny - self.y)
        self.x, self.y = nx, ny
        if v < self.frac * self.seed:
            self.miss += 1
            if self.miss >= self.patience:
                self.dead = True
            return None
        self.miss = 0
        # Drift the template toward what the mark looks like NOW, slowly. She turns and
        # the light on it changes; a frozen template loses the mark for the wrong reason.
        nt = tpl_of(g, nx, ny, self.r)
        if nt is not None and nt.shape == self.t.shape:
            m = 0.85 * self.t + 0.15 * nt
            n = np.linalg.norm(m)
            if n > 1e-6:
                self.t = m / n
        return nx, ny


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--sweep', required=True)
    ap.add_argument('--chains', required=True, help='comma-separated confirmed chain ids')
    ap.add_argument('--out', required=True)
    ap.add_argument('--win', type=int, default=26, help='search radius, half-res px')
    ap.add_argument('--frac', type=float, default=0.45, help='paint where score >= frac*seed')
    ap.add_argument('--patience', type=int, default=8,
                    help='consecutive frames under frac before the mark is gone')
    ap.add_argument('--back', type=int, default=160, help='frames held for backward walk')
    a = ap.parse_args()

    sw = json.load(open(a.sweep))
    ids = [int(c) for c in a.chains.split(',') if c.strip() != '']
    chains = []
    for j in ids:
        t = sw['tracks'][j]
        pk = max(t['pts'], key=lambda p: p['ncc'])
        chains.append({'id': j, 'f0': t['f0'], 'f1': t['f1'], 'scale': pk.get('scale', 1.0),
                       'pts': {p['f']: (p['x'], p['y']) for p in t['pts']}, 'pk': pk})

    spots = {}
    stat = {'measured': 0, 'fwd': 0, 'back': 0}
    for c in chains:
        for f, (x, y) in c['pts'].items():
            spots.setdefault(f, []).append([x, y, c['scale']])
            stat['measured'] += 1

    buf = deque(maxlen=a.back)
    cap = cv2.VideoCapture(a.video)
    live = []
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        half = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2))
        buf.append(half)

        for c in chains:
            if fi == c['f0']:
                # Walk BACKWARD through the frames already decoded.
                seed = (c['pts'][c['f0']][0] // 2, c['pts'][c['f0']][1] // 2)
                tr = Track(half, seed, c['scale'], a.win, a.frac, a.patience)
                pf = fi - 1
                for k in range(len(buf) - 2, -1, -1):
                    if pf < 0 or tr.dead:
                        break
                    got = tr.step(buf[k])
                    if got is not None and pf not in c['pts']:
                        spots.setdefault(pf, []).append([got[0] * 2, got[1] * 2, c['scale']])
                        stat['back'] += 1
                    pf -= 1
            if fi == c['f1']:
                seed = (c['pts'][c['f1']][0] // 2, c['pts'][c['f1']][1] // 2)
                live.append((Track(half, seed, c['scale'], a.win, a.frac, a.patience), c))

        for tr, c in list(live):
            if fi <= c['f1']:
                continue
            got = tr.step(half)
            if tr.dead:
                live.remove((tr, c))
            elif got is not None:
                spots.setdefault(fi, []).append([got[0] * 2, got[1] * 2, c['scale']])
                stat['fwd'] += 1
        fi += 1
    cap.release()

    json.dump({'video': a.video, 'frames': fi, 'chains': ids,
               'spots': {str(k): v for k, v in sorted(spots.items())}, 'stats': stat},
              open(a.out, 'w'))
    print(json.dumps({'frames': fi, 'painted_frames': len(spots), **stat}))


main()
