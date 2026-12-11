"""Detect and erase the Halara garment marks in one pass.

Replaces logo_scan.py + logo_erase.py, which disagreed with each other in three ways
that between them left marks on screen and painted clean fabric:

  1. logo_scan reported the TEMPLATE MATCH location inside a +-38px search window
     rather than the location of the blob that triggered the search. The mask could
     therefore land up to 60px from the mark it was meant to cover. Measured on the
     test clip: the badge at (600,456) got a mask at (602,445) sized 15px -- it
     clipped the corner and the badge survived intact.

  2. Track association took the FIRST open track within 34px, not the nearest, and
     let several detections from one sample join one track. On a rack of leggings
     with badges ~40px apart that builds a chimera track that hops between garments;
     a track with 50 points across 25 samples is hopping, not tracking. Interpolating
     between its points then drags a mask ACROSS the fabric between two badges, which
     is where the "smudging" came from. It was never an inpainting artifact.

  3. Masks existed only at 6fps detector samples and were interpolated between them,
     so a mark was covered only as accurately as that straight line happened to be.

Here the blob IS the anchor (the template is only a classifier, in a window too tight
to wander), every mark is tracked by local NCC at EVERY frame forward and backward,
and association is nearest-first with one detection per tracker per sample.

The fill is also different. Telea inpainting pulls surrounding pixels inward and across
a colour boundary it pulls from both sides, which smears. Fabric is better served by
fitting a shaded surface to a ring of cloth around the mark -- robustly, so a ring that
straddles two garments is fitted to the near one only -- and adding back the grain.
"""
import argparse, json, os, sys
from collections import deque

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logo_scan as S

SAMPLE_FPS = 6.0
DETECT_MIN = 0.58     # template score to ACCEPT a blob as a mark (same bar as before)
TRACK_MIN = 0.46      # looser score to KEEP following one already accepted
TRACK_REFRESH = 0.72  # above this the tracker re-learns the mark's current appearance
SEARCH_PAD = 14       # px the mark may move between frames
LOST_MAX = 8          # frames a tracker may fail before it is dropped
BACK_FRAMES = 20      # frames of history kept so a new mark is erased before detection
MARK_GROW = 3
MARK_MAX_R = 60       # a garment mark filling more of the frame than this is not one         # px of mask beyond the blob, for the mark's soft edge
MIN_BRIGHT = 195.0    # a mark is printed in white ink; below this the tracker has
                      # drifted onto plain cloth and must not keep punching a hole
KEEP_CLS_MIN = 0.50   # template score a tracked mark must keep scoring to stay painted
RING_MIN = 45.0       # the mark must be much brighter than the cloth AROUND it.
                      # Measured on the rack clip: real marks 144/147/155/162/165/179/
                      # 202/225, white wall and pegboard 21/41. Brightness alone does
                      # not separate these -- a white wall is bright too, which is how
                      # a tracker came to slide along one painting discs on it.


def classify(gray, cx, cy, bw, bh, templates):
    """Score a blob against the real glyph crops, in a window tight to the blob.

    The window is the blob plus 6px: the match cannot drift onto something else and
    then be reported as the mark's position, which is defect (1) above.
    """
    H, W = gray.shape[:2]
    pad = 6
    x0, y0 = max(0, int(cx - bw / 2) - pad), max(0, int(cy - bh / 2) - pad)
    x1, y1 = min(W, int(cx + bw / 2) + pad + 1), min(H, int(cy + bh / 2) + pad + 1)
    win = gray[y0:y1, x0:x1]
    if win.shape[0] < 6 or win.shape[1] < 6:
        return 0.0, None
    best, bname = 0.0, None
    for name, t in templates:
        th, tw = t.shape[:2]
        base = max(bw / float(tw), bh / float(th))
        for mult in (0.8, 1.0, 1.25):
            s = base * mult
            w, h = int(round(tw * s)), int(round(th * s))
            if w < 6 or h < 6 or w > win.shape[1] or h > win.shape[0]:
                continue
            tt = cv2.resize(t, (w, h),
                            interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            mx = float(cv2.matchTemplate(win, tt, cv2.TM_CCOEFF_NORMED).max())
            if mx > best:
                best, bname = mx, name
    return best, bname


def need_cls(r):
    """How template-like a mark must be, given how much it is about to repaint.

    Measured on the probe clip: real marks score 0.83-0.93 at radius 15-16, while the
    smears painted over the white backdrop at frames 343-345 scored 0.57-0.60 at
    radius 38-39. A flat bar cannot separate them, but the pairing of a big mask with
    weak evidence is exactly what a false positive looks like -- and a big mask is
    also what makes one visible.
    """
    return DETECT_MIN if r <= 14.0 else min(0.80, DETECT_MIN + (r - 14.0) * 0.016)


def need_ring(r):
    return RING_MIN if r <= 14.0 else RING_MIN + (r - 14.0) * 5.0


def ring_contrast(gray, cx, cy, bw, bh):
    """How much brighter the blob is than the material immediately around it."""
    H, W = gray.shape[:2]
    r = max(3, int(max(bw, bh) / 2))
    Ro = r + max(6, int(r * 1.1))
    x0, y0 = max(0, int(cx) - Ro), max(0, int(cy) - Ro)
    x1, y1 = min(W, int(cx) + Ro + 1), min(H, int(cy) + Ro + 1)
    sub = gray[y0:y1, x0:x1].astype(np.float32)
    if sub.size < 36:
        return -1.0
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]
    d2 = (xx - (cx - x0)) ** 2 + (yy - (cy - y0)) ** 2
    inner = d2 <= r * r
    ring = (d2 > (r + 3) ** 2) & (d2 <= Ro * Ro)
    if int(inner.sum()) < 4 or int(ring.sum()) < 15:
        return -1.0
    return float(np.percentile(sub[inner], 85) - np.median(sub[ring]))


TOPHAT_KERNELS = (11, 21, 35)   # a mark 18px across barely responds to an 11px top-hat
TOPHAT_LEVELS = (55, 75, 95, 115, 140)   # levels enumerated, not one chosen.
                                # A percentile is the wrong instrument here: top-hat
                                # already measures LOCAL excess brightness, so a mark on
                                # cloth reads 120-140 whatever else is in shot, while a
                                # percentile tracks the rest of the frame. On a shot
                                # holding a big white garment the 99th percentile rose to
                                # 143-191 and hid a mark responding at 127-139.
AREA_MIN, AREA_MAX = 14, 2600


def find_blobs(gray, hsv, zones):
    """Bright compact marks on cloth, enumerated across scales and levels.

    Rewritten twice. logo_scan.candidate_blobs used ONE 15px top-hat at the frame's
    99.3rd percentile; on a busy frame that threshold hit 142, so a badge responded
    only at its rim and broke into specks the area gate dropped. A single absolute
    level is no better: measured on this clip, 45 merges marks into oversized regions,
    90 finds 5 of 5 on one frame, 105 finds none on another. A mark is simply not
    stable at any one level, so enumerate several and keep every candidate that passes
    the gates, de-duplicated by position -- recall first, gates to discriminate.
    """
    H, W = gray.shape[:2]
    found = []
    for k in TOPHAT_KERNELS:
        el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, el)
        for thr in TOPHAT_LEVELS:
            m = (th >= thr).astype(np.uint8)
            if not m.any():
                continue
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE,
                                 cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            nlab, lab, st, cent = cv2.connectedComponentsWithStats(m, 8)
            if nlab > 900:          # a frame of noise; this level says nothing
                continue
            for i in range(1, nlab):
                x, y, w, h, area = st[i]
                if not (AREA_MIN <= area <= AREA_MAX):
                    continue
                if not (4 <= w <= 90 and 4 <= h <= 90):
                    continue
                ar = w / float(h or 1)
                if ar < 0.28 or ar > 3.6:
                    continue
                found.append((float(cent[i][0]), float(cent[i][1]), int(w), int(h)))

    # Collapse only candidates that are the SAME region seen at several levels, then
    # gate, then de-duplicate. Doing it the other way round cost a real mark: a 27x14
    # component failed the whiteness gate, but because it was larger it had already
    # suppressed the 13x11 component 5px away that passed every gate, so the glyph on
    # the grey legging survived the whole pass.
    # Collapse duplicates by POSITION ONLY, with no ordering and no cap. The first
    # version sorted by descending area and kept the first 400: on a frame holding a
    # big white garment, hundreds of large bright regions filled that budget before a
    # 9x14 garment mark was ever reached, so the mark vanished from the frame's
    # candidates while passing every gate when tested on its own. That is what made
    # the erasure flicker -- clean on frame 45, logo back on 47, 54, 55 and 66.
    seen = {}
    for b in found:
        key = (int(b[0] / 3.0), int(b[1] / 3.0), int(b[2] / 4), int(b[3] / 4))
        if key not in seen or (b[2] * b[3]) < (seen[key][2] * seen[key][3]):
            seen[key] = b          # keep the TIGHTEST reading of a repeated region
    rough = list(seen.values())

    passed = []
    for (cx, cy, w, h) in rough:
        if zones and S._in_excluded(cx, cy, zones):
            continue
        xi, yi = int(cx), int(cy)
        rr = max(3, int(max(w, h) * 0.4))
        core = gray[max(0, yi - rr):yi + rr, max(0, xi - rr):xi + rr]
        if not core.size or int(core.max()) < MIN_BRIGHT:
            continue          # cheap reject before the costly ring statistics
        x, y = int(cx - w / 2), int(cy - h / 2)
        pad = int(max(w, h) * 2.2) + 8
        ring = gray[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
        if ring.size and float(cv2.Laplacian(ring, cv2.CV_32F, ksize=3).var()) > S.TEXTURE_MAX:
            continue
        # Measure whiteness on the MARK's own pixels, not on a square window around
        # it. A square sized to the component is mostly the cloth the mark sits on,
        # so a glyph on a dark legging read v90 206-214 against a 230 bar and was
        # thrown away on every kernel and every level -- the one at (583,452) on
        # frame 97 survived the whole pass that way.
        x0b, y0b = max(0, x - 2), max(0, y - 2)
        win = gray[y0b:y + h + 2, x0b:x + w + 2]
        if not win.size:
            continue
        bright = win >= max(MIN_BRIGHT, float(win.max()) - 45.0)
        if bright.sum() < 6:
            continue
        hw = hsv[y0b:y + h + 2, x0b:x + w + 2]
        if float(np.percentile(hw[..., 2][bright], 90)) < S.WHITE_VAL_P90:
            continue
        if float(hw[..., 1][bright].mean()) > S.WHITE_SAT_MAX:
            continue
        passed.append((ring_contrast(gray, cx, cy, w, h), cx, cy, w, h))

    passed.sort(reverse=True)
    out = []
    for (rc, cx, cy, w, h) in passed:
        if any((cx - u[0]) ** 2 + (cy - u[1]) ** 2 < (0.6 * max(u[2], u[3]) + 4) ** 2
               for u in out):
            continue
        out.append((cx, cy, int(w), int(h)))
    return out[:60]


def refine_mark(gray, cx, cy, bw, bh, hsv=None):
    """Find the mark's true centre and extent around an approximate position.

    The blob from the top-hat pass is a good DETECTOR and a poor LOCALISER: the global
    threshold often catches only the brighter arc of a badge, or one stroke of a
    multi-stroke glyph, so a mask built from the blob's own size covers part of the
    mark and leaves the rest on screen.

    The first version answered that with a fixed ceiling -- no refinement wider than
    1.75x the blob or 26px -- to stop a mark next to something bright (pegboard, a
    cream garment) from merging with it and ballooning. That ceiling is wrong for a
    close-up: the bare glyph at frame 343 is about 45px across, seeded by a 10px
    fragment, so every refinement was refused and the glyph stayed on screen with a
    bite taken out of it.

    So grow the window until the bright region is fully inside it, and judge a leak by
    how much of the window the region fills rather than by its absolute size. A mark is
    a bright shape ENCLOSED by darker cloth; a leak runs off the edge of any window
    you give it.
    """
    H, W = gray.shape[:2]
    rad0 = max(bw, bh) / 2.0
    fallback = (float(cx), float(cy), rad0 + MARK_GROW)
    best = None
    win = int(max(9, rad0 * 3.0))
    for _ in range(4):
        x0, y0 = max(0, int(cx) - win), max(0, int(cy) - win)
        x1, y1 = min(W, int(cx) + win + 1), min(H, int(cy) + win + 1)
        sub = gray[y0:y1, x0:x1]
        if sub.size < 36:
            break
        border = np.concatenate([sub[0, :], sub[-1, :], sub[:, 0], sub[:, -1]]).astype(np.float32)
        bg = float(np.median(border))
        peak = float(sub.max())
        if peak - bg < 12.0:
            break
        thr = bg + max(14.0, 0.42 * (peak - bg))
        m = (sub >= thr).astype(np.uint8)
        if hsv is not None:
            # A garment mark is white; the swing tag beside it is saturated green.
            # Without this the growing region merged with the card, the merged blob
            # filled the window, the leak guard fired, and the glyph fell back to a
            # 6px mask -- which is why it survived at frame 329 while scoring 0.74.
            m = m * (hsv[y0:y1, x0:x1, 1] <= S.WHITE_SAT_MAX + 25).astype(np.uint8)
        # join the separate strokes of a glyph, at a scale that follows the mark
        kk = int(max(3, min(11, rad0 * 0.9)))
        kk += (kk + 1) % 2
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
        nlab, lab = cv2.connectedComponents(m)
        if nlab < 2:
            break
        iy, ix = int(round(cy)) - y0, int(round(cx)) - x0
        li = int(lab[iy, ix]) if (0 <= iy < lab.shape[0] and 0 <= ix < lab.shape[1]) else 0
        if li == 0:
            # a badge is a white ring around a dark glyph, so its own centroid sits on
            # dark pixels and belongs to no label. Take the ring nearest to it.
            ys, xs = np.nonzero(m)
            if len(xs) == 0:
                break
            d = (xs - ix) ** 2 + (ys - iy) ** 2
            k = int(d.argmin())
            if d[k] > (rad0 * 2.5) ** 2:
                break
            li = int(lab[ys[k], xs[k]])
        comp = (lab == li)
        ys, xs = np.nonzero(comp)
        if len(xs) < 4:
            break
        (ex, ey), er = cv2.minEnclosingCircle(np.stack([xs, ys], axis=1).astype(np.int32))
        touches = (xs.min() <= 1 or ys.min() <= 1 or
                   xs.max() >= sub.shape[1] - 2 or ys.max() >= sub.shape[0] - 2)
        if touches:
            # Widen BEFORE judging. The fill-fraction test used to run first, and a
            # small seed inside a big mark fills a window cut to the seed's size --
            # the glyph at frame 329 filled 38% of its first 21x21 window and was
            # called a leak on the opening iteration, so it never grew past 6px.
            win *= 2
            if win > 90:
                break
            continue
        if comp.sum() > 0.35 * sub.size:
            break          # enclosed and still enormous: cloth or background
        best = (x0 + float(ex), y0 + float(ey), float(er) + MARK_GROW)
        break
    if best is None:
        return fallback
    if best[2] > MARK_MAX_R:
        return fallback
    return best


class Tracker(object):
    __slots__ = ("cx", "cy", "w", "h", "patch", "lost", "tpl", "score")

    def __init__(self, cx, cy, w, h, patch, tpl, score):
        self.cx, self.cy, self.w, self.h = float(cx), float(cy), int(w), int(h)
        self.patch, self.tpl, self.score, self.lost = patch, tpl, score, 0

    def radius(self):
        return max(self.w, self.h) / 2.0 + MARK_GROW

    def step(self, gray):
        """Re-localise in a small window around the last position."""
        H, W = gray.shape[:2]
        ph, pw = self.patch.shape[:2]
        pad = SEARCH_PAD
        x0 = max(0, int(self.cx - pw / 2) - pad)
        y0 = max(0, int(self.cy - ph / 2) - pad)
        x1 = min(W, int(self.cx + pw / 2) + pad + 1)
        y1 = min(H, int(self.cy + ph / 2) + pad + 1)
        win = gray[y0:y1, x0:x1]
        if win.shape[0] < ph or win.shape[1] < pw:
            self.lost += 1
            return False
        res = cv2.matchTemplate(win, self.patch, cv2.TM_CCOEFF_NORMED)
        _, mx, _, mloc = cv2.minMaxLoc(res)
        if mx < TRACK_MIN:
            self.lost += 1
            return False
        nx, ny = x0 + mloc[0], y0 + mloc[1]
        crop = gray[ny:ny + ph, nx:nx + pw]
        if crop.size == 0 or float(np.percentile(crop, 90)) < MIN_BRIGHT:
            # appearance AND persistence: a tracker that has slid onto plain fabric
            # still scores well against its own blurred patch. Brightness is the
            # independent property that catches it.
            self.lost += 1
            return False
        self.cx, self.cy = nx + pw / 2.0, ny + ph / 2.0
        self.lost = 0
        self.score = float(mx)
        if mx >= TRACK_REFRESH:
            self.patch = crop.copy()
        return True


TAG_HUE = (58, 98)     # OpenCV hue of the Halara swing tag's green
TAG_SAT_MIN = 55
TAG_VAL_MIN = 55
TAG_AREA_MIN = 1200    # the card, not a green thread
TAG_FILL_MIN = 0.55    # of its bounding box
TAG_RECT_MIN = 0.80    # of its minimum-area rectangle. A swing tag is a rectangle and
                       # a houseplant is not: measured on this clip, the card scores
                       # 0.91 while the green leaves behind the rack score 0.61-0.64.
                       # Without this, bright highlights on a green GARMENT would be
                       # blanked as if they were printing on a tag.
TAG_PRINT_DV = 30      # how much brighter than the card a printed pixel must be


def tag_print_mask(bgr, hsv):
    """Pixels of the BRANDING printed on a swing tag.

    The card itself stays. Reconstructing a body and a background behind a swinging
    tag is where the earlier attempt left visible patches, and an unbranded hang tag
    is an ordinary thing to see on a garment -- it is the wordmark and glyph ON the
    card that have to go, and they can be replaced with the card's own green.

    Nothing here reads text. Whatever is printed on the card is brighter than the
    card, so blanking everything brighter removes the wordmark, the glyph and the
    small print in one step, with no OCR to miss a word it could not resolve.
    """
    H, W = bgr.shape[:2]
    fill = np.zeros_like(bgr)
    h, sa, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    green = ((h >= TAG_HUE[0]) & (h <= TAG_HUE[1]) &
             (sa >= TAG_SAT_MIN) & (v >= TAG_VAL_MIN)).astype(np.uint8)
    if green.sum() < TAG_AREA_MIN:
        return None
    raw = green.copy()
    # closing makes the card one solid component -- and swallows the lettering with it,
    # because the strokes are thinner than the kernel. Keep the raw mask: the card is
    # found from the closed one, the printing is whatever the RAW one says is not green.
    green = cv2.morphologyEx(green, cv2.MORPH_CLOSE,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    nlab, lab, st, _c = cv2.connectedComponentsWithStats(green, 8)
    out = np.zeros((H, W), np.uint8)
    any_card = False
    for i in range(1, nlab):
        x, y, w, hgt, area = st[i]
        if area < TAG_AREA_MIN or w < 26 or hgt < 26:
            continue
        if area / float(w * hgt) < TAG_FILL_MIN:
            continue
        comp = (lab[y:y + hgt, x:x + w] == i).astype(np.uint8)
        cs0, _h0 = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cs0:
            continue
        rw, rh = cv2.minAreaRect(max(cs0, key=cv2.contourArea))[1]
        if rw * rh <= 0 or area / float(rw * rh) < TAG_RECT_MIN:
            continue
        card = (lab[y:y + hgt, x:x + w] == i)
        bare = raw[y:y + hgt, x:x + w] > 0
        # The printing punches holes in the green component -- the card measured 0.85
        # of its own bounding box, the missing 0.15 being the wordmark and glyph. So
        # fill the card's outline first; otherwise the region searched for printing
        # excludes exactly the pixels the printing occupies.
        # The card is a rectangle, so take its minimum-area rectangle and work inside
        # that. A convex hull of the component overshoots a tilted card's corners into
        # the background; intersecting the hull with a dilated copy of the component
        # fixed the overshoot but re-opened the holes -- a 27px letter is far wider
        # than a 5px dilation can close -- so the centres of the large letters fell
        # outside the searched region and most of the wordmark stayed legible.
        rect = cv2.minAreaRect(max(cs0, key=cv2.contourArea))
        solid = np.zeros(card.shape, np.uint8)
        cv2.fillConvexPoly(solid, cv2.boxPoints(rect).astype(np.int32), 1)
        inside = cv2.distanceTransform(solid, cv2.DIST_L2, 3) >= 8.0
        if not inside.any() or not bare.any():
            continue
        sub = bgr[y:y + hgt, x:x + w].astype(np.float32)
        base_bgr = np.median(sub[bare & inside] if (bare & inside).any() else sub[bare],
                             axis=0)
        # Distance from the card's own colour, rather than a test for "not green":
        # a stroke's anti-aliased edge IS partly green and was being left behind, which
        # left most of the wordmark legible after the first attempt.
        dist = np.abs(sub - base_bgr).sum(axis=2)
        printed = (inside & (dist >= TAG_PRINT_DV * 2.0)).astype(np.uint8)
        printed = cv2.morphologyEx(printed, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        printed = cv2.morphologyEx(printed, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        printed = cv2.dilate(printed, np.ones((3, 3), np.uint8), iterations=3)
        printed = (printed > 0) & inside
        n2, l2, s2, _ = cv2.connectedComponentsWithStats(printed.astype(np.uint8), 8)
        keep = np.zeros(printed.shape, bool)
        gsub = cv2.cvtColor(bgr[y:y + hgt, x:x + w], cv2.COLOR_BGR2GRAY)
        card_lum = float(np.median(gsub[bare & inside])) if (bare & inside).any() else 128.0
        for j in range(1, n2):
            a2 = s2[j][4]
            if a2 < 10 or a2 > 0.5 * area:
                continue
            # Printing is LIGHTER than the card; the card's own edge, its shadow and
            # the hole for the string are darker. Measured on two frames of the same
            # tag: wordmark and glyph +9 to +19 luminance, edges and shadow -10 to
            # -54. A size cap cannot tell them apart -- the wordmark came to 1492px
            # against a 1436 cap on one frame and 1756 against 1786 on the next, so
            # the word was blanked on one and left legible on the other.
            if float(np.median(gsub[l2 == j])) - card_lum < 4.0:
                continue
            keep |= (l2 == j)
        if not keep.any():
            continue
        # Fill from the card's own colour field. The directional fill is right for
        # cloth but wrong here: the wordmark is ~90px wide and interpolating across
        # that span left a bright streak where the text had been. The card is a flat
        # printed surface, so a lightly blurred copy of it with the print removed is
        # exactly what belongs underneath.
        patch = bgr[y:y + hgt, x:x + w].astype(np.float32)
        tmp = patch.copy()
        tmp[keep] = base_bgr
        # Diffuse the card's surrounding colour inwards instead of blurring once
        # around a hole stuffed with the card's GLOBAL median: the card is lit
        # unevenly, so a single blur left each patch at the average shade and the
        # blanked tag came out blotchy, in rectangles.
        for _ in range(8):
            sm = cv2.GaussianBlur(tmp, (0, 0), 4.0)
            tmp[keep] = sm[keep]
        smooth = tmp
        region = out[y:y + hgt, x:x + w]
        region[keep] = 255
        fr_ = fill[y:y + hgt, x:x + w]
        fr_[keep] = np.clip(smooth[keep], 0, 255).astype(np.uint8)
        any_card = True
    return (out, fill) if any_card else None


def _directional_fill(sub, hole):
    """Fill each hole pixel from the nearest real pixel left, right, above and below.

    A single fitted surface cannot sit on a mark that straddles two garments: whichever
    material owns more of the ring wins the whole patch, which is how a badge on maroon
    came back as a black disc. Four directions keep each side of an edge supplied by
    its own side, so a boundary running under a mark is carried across it.
    """
    hh, ww = hole.shape
    valid = ~hole
    big = 10 ** 6
    cols = np.arange(ww)[None, :].repeat(hh, 0)
    rows = np.arange(hh)[:, None].repeat(ww, 1)

    li = np.maximum.accumulate(np.where(valid, cols, -big), axis=1)
    ri = np.minimum.accumulate(np.where(valid, cols, big)[:, ::-1], axis=1)[:, ::-1]
    ui = np.maximum.accumulate(np.where(valid, rows, -big), axis=0)
    di = np.minimum.accumulate(np.where(valid, rows, big)[::-1, :], axis=0)[::-1, :]

    num = np.zeros((hh, ww, 3), np.float32)
    den = np.zeros((hh, ww, 1), np.float32)
    for src_i, axis in ((li, 1), (ri, 1), (ui, 0), (di, 0)):
        ok = np.abs(src_i) < big // 2
        if axis == 1:
            gi = np.clip(src_i, 0, ww - 1)
            vals = np.take_along_axis(sub, gi[..., None].repeat(3, 2), axis=1)
            dist = np.abs(cols - gi).astype(np.float32)
        else:
            gi = np.clip(src_i, 0, hh - 1)
            vals = np.take_along_axis(sub, gi[..., None].repeat(3, 2), axis=0)
            dist = np.abs(rows - gi).astype(np.float32)
        w = np.where(ok, 1.0 / (dist + 1.0) ** 2, 0.0).astype(np.float32)[..., None]
        num += vals * w
        den += w
    return num / np.maximum(den, 1e-6)


def repair(frame, marks, rng, extra=None):
    extra_fill = None
    if isinstance(extra, tuple):
        extra, extra_fill = extra
    """Replace every masked region with the material around it."""
    H, W = frame.shape[:2]
    hole_full = np.zeros((H, W), np.uint8)
    for (cx, cy, r) in marks or []:
        cv2.circle(hole_full, (int(round(cx)), int(round(cy))), int(round(r)), 255, -1)
    if extra is not None:
        hole_full = np.maximum(hole_full, extra)
    if not hole_full.any():
        return frame

    soft = cv2.GaussianBlur(hole_full.astype(np.float32) / 255.0, (0, 0), 1.3)
    soft = np.clip(soft * 1.3, 0.0, 1.0)

    out = frame.astype(np.float32)
    nlab, lab, st, _c = cv2.connectedComponentsWithStats(hole_full, 8)
    for i in range(1, nlab):
        x, y, w, h, _a = st[i]
        pad = int(max(10, max(w, h) * 1.0))
        x0, y0 = max(0, x - pad), max(0, y - pad)
        x1, y1 = min(W, x + w + pad), min(H, y + h + pad)
        sub = frame[y0:y1, x0:x1].astype(np.float32)
        hh, ww = sub.shape[:2]
        if hh < 5 or ww < 5:
            continue
        hole = hole_full[y0:y1, x0:x1] > 0
        if not hole.any() or hole.all():
            continue

        filled = _directional_fill(sub, hole)

        # grain, measured on the real material in the window so the patch is not
        # smoother than its surroundings -- a suspiciously clean disc reads as an edit.
        hf = (sub - cv2.GaussianBlur(sub, (0, 0), 1.2))[~hole]
        sigma = float(np.clip(hf.std(), 0.0, 5.0))
        if sigma > 0.4:
            nz = cv2.GaussianBlur(rng.normal(0.0, 1.0, (hh, ww)).astype(np.float32),
                                  (0, 0), 0.7)
            sd = float(nz.std()) or 1.0
            filled = filled + (nz * (sigma / sd))[..., None]

        if extra_fill is not None:
            given = extra[y0:y1, x0:x1] > 0
            if given.any():
                filled[given] = extra_fill[y0:y1, x0:x1][given].astype(np.float32)
        a3 = soft[y0:y1, x0:x1][..., None]
        out[y0:y1, x0:x1] = filled * a3 + out[y0:y1, x0:x1] * (1.0 - a3)
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--templates", required=True)
    ap.add_argument("--det", help="text-detection json, to mask out caption zones")
    ap.add_argument("--out", required=True)
    ap.add_argument("--report")
    ap.add_argument("--max-seconds", type=float)
    ap.add_argument("--crf", default="18")
    ap.add_argument("--detect-fps", type=float, default=0.0,
                    help="0 (default) = detect on EVERY frame. A value runs detection "
                         "on that sample grid instead and leans on the tracker between "
                         "samples, which is cheaper but only as good as the tracking.")
    a = ap.parse_args()

    templates = S.load_templates(a.templates)
    zones = S.caption_zones(a.det) if a.det else None
    rng = np.random.default_rng(12345)

    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    step = 1 if not a.detect_fps else max(1, int(round(fps / a.detect_fps)))

    tmp = a.out + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))

    audit = []             # every mark painted, with the numbers behind it
    buf = deque()          # [gray, frame, marks]
    live = []
    idx = written = covered = 0
    per_frame = []

    def flush_one():
        gray_, frame_, marks_, tagm_ = buf.popleft()
        vw.write(repair(frame_, marks_, rng, tagm_))
        per_frame.append(len(marks_))
        return len(marks_) or (1 if tagm_ is not None else 0)

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if a.max_seconds and idx / fps > a.max_seconds:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        buf.append([gray, frame, [], tag_print_mask(frame, cv2.cvtColor(frame, cv2.COLOR_BGR2HSV))])

        # follow everything already known, on EVERY frame
        for tr in list(live):
            tr.step(gray)
            if tr.lost > LOST_MAX:
                live.remove(tr)

        # detect, and adopt anything new
        if idx % step == 0:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            for (bx, by, bw, bh) in find_blobs(gray, hsv, zones):
                if ring_contrast(gray, bx, by, bw, bh) < RING_MIN:
                    continue
                sc, tpl = classify(gray, bx, by, bw, bh, templates)
                if sc < DETECT_MIN:
                    continue
                near, nd = None, 1e9
                for tr in live:
                    d = (tr.cx - bx) ** 2 + (tr.cy - by) ** 2
                    if d < nd:
                        near, nd = tr, d
                if near is not None and nd <= 18 ** 2:
                    # snap the tracker to the fresh detection. This has to happen
                    # BEFORE the frame's marks are emitted: emitting first meant a
                    # stale tracker painted its old position and the mark that had
                    # just been detected stayed on screen for that frame.
                    near.cx, near.cy, near.w, near.h = float(bx), float(by), int(bw), int(bh)
                    near.lost = 0
                    continue
                ph, pw = int(bh) + 6, int(bw) + 6
                py, px = int(by - ph / 2), int(bx - pw / 2)
                if py < 0 or px < 0 or py + ph > H or px + pw > W:
                    continue
                tr = Tracker(bx, by, bw, bh, gray[py:py + ph, px:px + pw].copy(), tpl, sc)
                live.append(tr)
                # erase it in the frames ALREADY buffered, so a mark is gone before
                # the frame that first noticed it rather than popping into view.
                back = Tracker(bx, by, bw, bh, tr.patch.copy(), tpl, sc)
                for j in range(len(buf) - 2, -1, -1):
                    if not back.step(buf[j][0]):
                        if back.lost > 3:
                            break
                        continue
                    if ring_contrast(buf[j][0], back.cx, back.cy, back.w, back.h) < RING_MIN:
                        break
                    buf[j][2].append(refine_mark(buf[j][0], back.cx, back.cy,
                                                 back.w, back.h))

        # emit this frame's marks once, from the final tracker state
        for tr in live:
            if tr.lost != 0:
                continue
            rc = ring_contrast(gray, tr.cx, tr.cy, tr.w, tr.h)
            if rc < RING_MIN:
                continue
            # Re-score against the templates every frame. tr.score is the tracker's
            # match against its OWN patch, which sits near 1.0 by construction and
            # says nothing about whether the thing being tracked is still a Halara
            # mark -- a hanger hook tracks itself perfectly too.
            cs, _t = classify(gray, tr.cx, tr.cy, tr.w, tr.h, templates)
            if cs < KEEP_CLS_MIN:
                continue
            mk = refine_mark(gray, tr.cx, tr.cy, tr.w, tr.h, hsv)
            if cs < need_cls(mk[2]) or rc < need_ring(mk[2]):
                # the refinement wants to repaint more than this evidence supports;
                # fall back to the tight mask rather than abandon a real mark
                mk = (float(tr.cx), float(tr.cy), max(tr.w, tr.h) / 2.0 + MARK_GROW)
                if cs < need_cls(mk[2]) or rc < need_ring(mk[2]):
                    continue
            buf[-1][2].append(mk)
            audit.append({"f": idx, "x": round(mk[0], 1), "y": round(mk[1], 1),
                          "r": round(mk[2], 1), "ring": round(rc, 1),
                          "cls": round(float(cs), 3), "tpl": tr.tpl})

        if len(buf) > BACK_FRAMES:
            covered += 1 if flush_one() else 0
            written += 1
        idx += 1

    while buf:
        covered += 1 if flush_one() else 0
        written += 1
    cap.release()
    vw.release()

    os.system('ffmpeg -y -v error -i "%s" -i "%s" -map 0:v -map 1:a? -c:v libx264 '
              '-crf %s -preset veryfast -pix_fmt yuv420p -c:a copy -shortest "%s"'
              % (tmp, a.video, a.crf, a.out))
    if os.path.exists(tmp):
        os.remove(tmp)

    if a.report:
        json.dump({"video": a.video, "frames": written, "frames_with_marks": covered,
                   "marks_per_frame": per_frame, "marks": audit},
                  open(a.report, "w", encoding="utf-8"), indent=1)
    print("frames %d   frames_with_marks %d   max_marks_in_a_frame %d   -> %s"
          % (written, covered, max(per_frame) if per_frame else 0, a.out))


if __name__ == "__main__":
    main()
