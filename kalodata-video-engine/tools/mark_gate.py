"""Two questions the pipeline never asked: is this point ON the mark, and is a mark here?

Both delivered defects traced to the same place, and neither was an eraser weakness.

  7618978136344104205 f8: the sweep's own chain put the spot at (392,701) between a
  smooth walk through (383,709) and (382,709). The eraser dutifully painted 1328 px of
  clean fabric there and left the glyph, ten pixels away, untouched. A logo survived.

  7596863653081550093 f608-f621: the walk had wandered onto a bare leg beside a bright
  step. Top-hat at those spots reads 5 to 10 -- there is no bright thing there at all --
  and the eraser pulled the step across the silhouette on every one of them. A patch
  that is visible is its own failure, and this one is visible.

So the tracker may keep being generous; the paint must not be. What is added here is a
pair of checks with opposite jobs.

PATH. A mark is sewn to a garment, so it moves the way the garment moves: smoothly. An
isolated one-frame displacement is therefore not motion, it is the tracker losing hold,
and a median over five frames removes exactly that while leaving real motion alone (the
median of a monotone run is its middle value). On f8 above, x goes 385, 383, 392, 382,
381 and the median returns 383 -- back onto the glyph. This is not a smoothing for
looks; it is the only thing here that can put a wrong point right rather than merely
decline to paint it.

PRESENCE. Top-hat AT the spot, not the brightest thing near it. The distinction matters:
measured over all 15,053 painted spots, the brightest-nearby reading cannot tell the
smudge frames (141-187, because a floor is in the window) from real marks, while the
at-the-spot reading puts them at 5-10 against 60-111. A spot the gate refuses has no
compact bright structure under it, so declining to paint cannot leave a visible mark --
there is nothing there to leave. That is why the gate is safe in the direction that
matters, and it is the reason to prefer it to a global tightening of the eraser, which
would have traded real coverage for these.
"""
import cv2
import numpy as np

K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))

# Above the whole smudge run (max 10) and far below any confirmed mark on that video
# (60-111). 12/255 is under 5% local contrast: not a logo anyone can see.
FLOOR = 12.0
LINK = 20       # px: the furthest two frames of one mark can be apart


def at_spot(gray, x, y, r=3):
    """How bright is THIS place above its own surround, in both polarities.

    Both, because the glyph is light on dark leggings but a hang tag is not, and a gate
    that only knows about bright things would quietly stop painting tags.
    """
    H, W = gray.shape
    x, y = int(x), int(y)
    x0, y0 = max(0, x - 14), max(0, y - 14)
    x1, y1 = min(W, x + 15), min(H, y + 15)
    g = gray[y0:y1, x0:x1]
    if g.shape[0] < 12 or g.shape[1] < 12:
        return 0.0
    hi = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, K)
    lo = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, K)
    th = cv2.GaussianBlur(cv2.max(hi, lo), (0, 0), 1.0)
    cx, cy = x - x0, y - y0
    sub = th[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1]
    return float(sub.max()) if sub.size else 0.0


def present(gray, x, y, floor=FLOOR):
    """Is there anything here to erase?"""
    return at_spot(gray, x, y) >= floor


# There was a snap() here that moved each point onto the strongest structure within
# 4 px, meant as a gentle recentring. It was measured and removed. Beside a silhouette
# the strongest structure within 4 px is the EDGE, so on 7596863653081550093 it walked
# all fourteen smudge spots up-left onto the bright step, lifting their reading from
# 6-10 to 18-20 and carrying them straight back over this floor: the snap was feeding
# the gate the very thing the gate exists to refuse. The tracker's own rule applies to
# recentring as much as to searching -- looking for the brightest thing nearby finds
# the brightest thing nearby, not the mark. The median already puts wrong points right,
# and the walk already centres on the mark while it tracks; nothing here needs to move
# a point toward contrast.

def chains(out, cuts):
    """Link the per-frame points into one track per mark.

    Needed because 2,919 of 11,115 painted frames carry more than one mark, and a median
    taken across a frame's whole list would average two marks into a point on neither.
    """
    cuts = set(cuts)
    live, done = [], []
    for f in sorted(out):
        pts = [tuple(p) for p in out[f]]
        nxt = []
        for ch in live:
            lf, lx, ly = ch[-1]
            if f - lf != 1 or f in cuts:
                done.append(ch)
                continue
            best, bd = None, LINK ** 2 + 1
            for p in pts:
                d = (p[0] - lx) ** 2 + (p[1] - ly) ** 2
                if d < bd:
                    best, bd = p, d
            if best is None:
                done.append(ch)
            else:
                pts.remove(best)
                ch.append((f, best[0], best[1]))
                nxt.append(ch)
        for p in pts:
            nxt.append([(f, p[0], p[1])])
        live = nxt
    return done + live


def smooth(chain, w=2):
    """Median-filter a track. Leaves smooth motion alone; removes isolated jumps."""
    n = len(chain)
    if n < 3:
        return list(chain)
    xs = [c[1] for c in chain]
    ys = [c[2] for c in chain]
    res = []
    for i in range(n):
        a, b = max(0, i - w), min(n, i + w + 1)
        res.append((chain[i][0],
                    int(np.median(xs[a:b])), int(np.median(ys[a:b]))))
    return res
