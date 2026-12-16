"""Erase the garment glyph frame by frame, and leave no trace that anything was erased.

Two things give a patch away on video. The first is a smooth fill: stretch fabric under
phone compression carries grain, and an inpainted disc that carries none reads as a
plastic smear even when the colour is perfect. So the fill gets noise matched to a ring
of real fabric around it, re-rolled every frame, because real grain changes every frame.
The second is flicker: a patch that jumps or pulses draws the eye straight to it. So the
mark is tracked in EVERY frame -- in a small search window around where it was last --
rather than sampled and interpolated, and the mask is feathered so no edge appears.

Audio is copied untouched. Video is re-encoded because a picture edit must be, at a
quality high enough that the re-encode is not itself the visible change.
"""
import cv2, numpy as np, os, sys, json, argparse, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fabric_feat import fabric_frac

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, 'sparkle_template.npy'))
TG = cv2.cvtColor(TPL, cv2.COLOR_BGR2GRAY).astype(np.float32)

SEARCH = 46        # px around the last position to look in
MASK_R = 18        # erase radius
FEATHER = 7        # px of soft edge
COAST = 10         # frames the track may be lost before it is dropped
MIN_PEAK = 20.0


NCC_ACQUIRE = 0.40     # to START following a mark (only at a reviewed track position)
NCC_KEEP = 0.32        # to keep following one already being followed
MAX_INTERP = 45        # frames a confirmed mark may be interpolated across
EDGE_COAST = 6         # frames to keep erasing past the last confirmation
FABRIC_MIN = 0.40      # the mark is printed ON the garment, so its surround must BE garment


def find_in_window(img, cx, cy, keep=NCC_KEEP):
    """Best glyph candidate near (cx,cy). Returns (x,y,score) or None.

    Brightness alone is not enough to follow: when the mark leaves frame the window
    still contains SOMETHING bright, and the first render duly inpainted a knuckle and
    a trainer. So a candidate has to match the glyph template to be followed at all --
    otherwise it counts as a miss and the track is allowed to die.
    """
    H, W = img.shape[:2]
    x0, y0 = max(0, cx - SEARCH), max(0, cy - SEARCH)
    x1, y1 = min(W, cx + SEARCH), min(H, cy + SEARCH)
    if x1 - x0 < 16 or y1 - y0 < 16:
        return None
    win = img[y0:y1, x0:x1]
    g = cv2.cvtColor(win, cv2.COLOR_BGR2GRAY)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k), (0, 0), 1.0)
    _, mv, _, ml = cv2.minMaxLoc(th)
    if mv < MIN_PEAK:
        return None
    px, py = x0 + ml[0], y0 + ml[1]
    R = 22
    pa = cv2.cvtColor(img[max(0, py - R):py + R, max(0, px - R):px + R],
                      cv2.COLOR_BGR2GRAY).astype(np.float32)
    best = 0.0
    for s in (0.6, 0.8, 1.0, 1.3, 1.7):
        kk = int(TG.shape[0] * s)
        if kk < 7 or kk >= min(pa.shape[:2]):
            continue
        r = cv2.matchTemplate(pa, cv2.resize(TG, (kk, kk)), cv2.TM_CCOEFF_NORMED)
        best = max(best, float(r.max()))
    if best < keep:
        return None
    # Template score alone put the patch on fingernails, a thumb and a trainer: a bright
    # specular blob scores like a small bright glyph. The mark is PRINTED on the garment,
    # so whatever surrounds it has to be garment -- one large, evenly coloured surface.
    frac, _ = fabric_frac(img, px, py)
    if frac < FABRIC_MIN:
        return None
    return (px, py, best)


def blob_radius(img, x, y):
    """How big the bright mark actually is here, so the disc covers all of it.

    A fixed radius is wrong: when the fabric swings the mark smears across more pixels
    than when it is still, and the first renders left a crescent of it behind on exactly
    those frames."""
    H, W = img.shape[:2]
    R = 34
    y0, y1 = max(0, y - R), min(H, y + R)
    x0, x1 = max(0, x - R), min(W, x + R)
    g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    if g.size == 0:
        return MASK_R
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k)
    pk = float(th.max())
    if pk < 8:
        return MASK_R
    ys, xs = np.where(th >= pk * 0.38)
    if len(xs) < 3:
        return MASK_R
    d = np.sqrt((xs - (x - x0)) ** 2.0 + (ys - (y - y0)) ** 2.0)
    r = float(np.percentile(d, 92)) + 5.0
    # 32 was far too generous: on a ~12 px mark it produced a 32 px disc that swallowed
    # the waistband, which both enlarged the visible patch and poisoned the ring stats.
    return int(np.clip(r, MASK_R, 22))


def erase(img, x, y, rng):
    """Erase the mark at (x, y), sizing the patch to the mark and refusing an outline.

    Two things this used to get wrong, both of them a constant standing in for a
    measurement.

    The window was 34 px and the search inside it stopped at 26, so anything larger was
    a component touching the rim -- which the code reads, correctly, as background -- and
    the patch fell through to a 9 px disc. On 7625474586288721182 the mark is a printed
    figure some 40 px across: four frames came out with most of it still on screen while
    its neighbours were clean, because the neighbours happened to fit. So: open the
    window wider when nothing CLOSED inside it, and keep the wider reading only if the
    blob closes there. A thing that closes is bounded, whatever its size; a thing that
    never closes is the background it always was, and the old refusal stands.

    The second is where a spot sits rather than how big it is. A tracked chain can walk
    off the garment onto its outline as the body turns, and the brightest thing there is
    the room behind her. Painting it lays fabric over the wall. A mark printed on fabric
    has fabric all round it, so the collar is one material; at an outline it is two.
    """
    def _smudge(out):
        """Is the finished patch bigger than any real mark?

        The tracker is deliberately generous and the eraser is the judge, which holds
        only while the judge recognises its own bad work. At f740 of 7674176431320091917
        a walk ended over kitchen equipment and the erase went down as a grey blur across
        shiny metal -- a patch far more visible than any mark.

        Flatness was the first instrument tried and it is the wrong one: that fill came
        out at 36 against a background of 46, because an inpaint over structure carries
        structure. Size is the right one HERE, where every earlier attempt to separate a
        mark from the room by size failed, because this measures the FINISHED PATCH, not
        which pixels to select. Over 145 erases on confirmed marks the patch reaches 892
        px and 52 px across at the very most; the kitchen smudge is 1948 px and 87 px
        across. The cap sits well clear of the largest real mark.
        """
        ch = np.abs(out.astype(np.int16) - img.astype(np.int16)).sum(2) > 6
        n = int(ch.sum())
        if n < 40:
            return False
        ys, xs = np.where(ch)
        w = max(int(xs.max() - xs.min()), int(ys.max() - ys.min())) + 1
        return n > 1400 or w > 70

    first = None
    for P in (34, 52, 72):
        info = {'spills': False, 'of_the_wall': False}
        out = _erase_at(img, x, y, rng, P, info)
        if info['of_the_wall']:
            return img          # this is the room, not a mark on her
        if not info['spills']:
            return img if _smudge(out) else out
        if first is None:
            first = out
    if first is not None and _smudge(first):
        return img
    return first            # too big to frame, but brighter than anything it touches


def _harmonic(win, sb, iters=140):
    """Carry the fabric's shading THROUGH the hole instead of flattening it.

    A plane and a Navier-Stokes inpaint both go flat over a large hole, and flat is what
    shows: at f15 of 7625474586288721182 the printed figure covers 578 px lying across a
    crease, and either fill leaves a smooth pale panel with the crease stopping at one
    edge and resuming at the other. Diffusing the boundary inward, with the real pixels
    reimposed outside the hole every step, solves for the surface the collar implies, so
    the crease runs on through. The grain is put back afterwards with the same noise the
    other fills get.
    """
    out = win.copy()
    if (~sb).any():
        out[sb] = win[~sb].mean(0)
    keep = ~sb
    for _ in range(iters):
        out = cv2.GaussianBlur(out, (0, 0), 2.0)
        out[keep] = win[keep]
    return out


def _erase_at(img, x, y, rng, P=34, info=None):
    """Replace the mark with fabric synthesised from the fabric touching it.

    Three things had to be true at once, and each was learned from a render that failed:

    1. Nothing may be propagated inward. TELEA pulls structure from the mask boundary,
       so near a waistband it paints a bright wedge into the leggings: the logo goes and
       an obvious pale cone takes its place.
    2. Only the mark may be painted. A blind disc at the edge of the garment spills onto
       the wall behind her and fills it with fabric colour, so the leggings grow a bulge.
    3. The fabric must be sampled NEXT TO the mark, not from a wide ring. At a garment
       edge a wide ring is half black leggings and half white wall; fit a colour to that
       and you get a grey disc painted over her hip -- which is what the wide ring did.

    So: find the blob that actually deviates from its local background, take the fabric
    in a narrow collar around THAT blob, fit a gradient through it, and lay it down only
    where the blob is.
    """
    H, W = img.shape[:2]
    y0, y1 = max(0, y - P), min(H, y + P)
    x0, x1 = max(0, x - P), min(W, x + P)
    win = img[y0:y1, x0:x1].astype(np.float32)
    if win.size == 0 or min(win.shape[:2]) < 12:
        return img
    wh, ww = win.shape[:2]
    cy, cx = y - y0, x - x0
    yy, xx = np.mgrid[0:wh, 0:ww].astype(np.float32)
    dy, dx = yy - cy, xx - cx
    rad = np.sqrt(dy * dy + dx * dx)
    W3 = np.array([0.114, 0.587, 0.299], np.float32)
    gray = win @ W3

    # the mark stands out from the fabric it sits on; a median over ~19 px is that fabric
    bg = cv2.medianBlur(gray.astype(np.uint8), 19).astype(np.float32)
    diff = np.abs(gray - bg)
    out_r = rad > 18
    noise_lvl = float(np.median(diff[out_r])) if out_r.any() else 4.0
    tol = max(3.0 * (noise_lvl + 1e-6), 10.0)
    # 17 px was too tight. Held up to camera, or caught mid-turn, the mark smears to
    # 30 px across; a search that stops at 17 clips it and leaves the ends on screen.
    # Escalate the threshold until the mark separates from whatever it is touching.
    # At one frame the mark sits against bright hair and the two fuse into a single
    # 663 px blob that reaches the rim; the rule "touches the rim means background"
    # then threw the MARK away and the patch landed on a stray pixel, leaving the logo
    # on screen. The mark is brighter than the clutter, so raising the bar splits them.
    rim = rad >= P - 9.0
    sel = np.zeros((wh, ww), np.uint8)

    # Does the mark fit in this window? Ask at the LOWEST threshold, where the mark is
    # whole, and look at the mass nearest the centre. If it reaches the rim the window
    # is too small and every reading taken in it is a reading of a fragment -- which is
    # why "a component closed" is not the test: raise the bar far enough and a corner of
    # any mark separates and closes, and the patch then covers that corner alone. On
    # 7625474586288721182 that left three strokes of a printed figure on screen while
    # the search reported success.
    if info is not None:
        d0 = cv2.morphologyEx(((diff > tol) & (rad <= P - 8.0)).astype(np.uint8),
                              cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n0, lab0 = cv2.connectedComponents(d0)
        pick, pd = 0, 1e9
        for k in range(1, n0):
            cy_, cx_ = np.where(lab0 == k)
            dd = float(np.sqrt(((cy_ - cy) ** 2 + (cx_ - cx) ** 2).min()))
            if dd < pd:
                pd, pick = dd, k
        info['spills'] = bool(pick and pd <= 11.0 and ((lab0 == pick) & rim).any())
    for mult in (1.0, 1.5, 2.1, 2.9, 3.8):
        dv = ((diff > tol * mult) & (rad <= P - 8.0)).astype(np.uint8)
        dv = cv2.morphologyEx(dv, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, lab = cv2.connectedComponents(dv)
        if n <= 1:
            break
        best, bestd = 0, 1e9
        for k in range(1, n):
            comp = lab == k
            if (comp & rim).any():
                continue
            cys, cxs = np.where(comp)
            dd = float(np.sqrt(((cys - cy) ** 2 + (cxs - cx) ** 2).min()))
            if dd < bestd:
                bestd, best = dd, k
        if best and bestd <= 11.0 and (lab == best).sum() >= 6:
            sel = (lab == best).astype(np.uint8)
            # A mark is not always one blob. The glyph is drawn as several strokes, and
            # when it is large or caught mid-turn they separate: on 7625474586288721182
            # the printed figure breaks into four pieces, the search took the piece
            # nearest the centre -- which closes, so nothing complained -- and the other
            # three stayed on screen for four frames while neighbouring frames, where it
            # happened to hold together, came out clean. Accrete the rest of the cluster:
            # any other bounded piece lying within the chosen piece's own reach, and then
            # within the reach of whatever that pulls in, so a row of strokes comes along
            # while a speck of noise on open fabric does not.
            for _ in range(4):
                sy, sx = np.where(sel > 0)
                ext = max(float(sy.max() - sy.min()), float(sx.max() - sx.min()), 6.0)
                reach = max(0.8 * ext, 6.0)
                grew = False
                for k in range(1, n):
                    comp = lab == k
                    if (comp & (sel > 0)).any() or (comp & rim).any() or comp.sum() < 4:
                        continue
                    ky, kx = np.where(comp)
                    d2 = ((ky[:, None] - sy[None, :]) ** 2
                          + (kx[:, None] - sx[None, :]) ** 2).min()
                    if float(np.sqrt(d2)) <= reach:
                        sel = ((sel > 0) | comp).astype(np.uint8)
                        grew = True
                if not grew:
                    break
            if info is not None:
                info['closed'] = True
            break
    # The ladder measures |gray - bg|, which cannot tell a white mark from a dark fold.
    # Where the glyph lies across a crease the two join into one mass that reaches the
    # rim, the mass is refused as background -- rightly, a fold IS background -- and the
    # ladder then raises its bar until a corner of the mark breaks free and covers that
    # corner alone. The mark is the BRIGHT part. Read the bright side on its own: if the
    # bright mass at the mark closes inside the window, it is the whole mark, folds and
    # all left out of it.
    pos = cv2.morphologyEx(((gray - bg) > tol).astype(np.uint8), cv2.MORPH_CLOSE,
                           np.ones((3, 3), np.uint8))
    npos, lpos = cv2.connectedComponents(pos)
    pk, pdist = 0, 1e9
    for k in range(1, npos):
        py_, px_ = np.where(lpos == k)
        dd = float(np.sqrt(((py_ - cy) ** 2 + (px_ - cx) ** 2).min()))
        if dd < pdist:
            pdist, pk = dd, k
    if pk and pdist <= 11.0 and not ((lpos == pk) & rim).any() and (lpos == pk).sum() >= 6:
        sel = ((sel > 0) | (lpos == pk)).astype(np.uint8)
        if info is not None:
            info['spills'] = False

    sel = cv2.dilate(sel, np.ones((3, 3), np.uint8), iterations=2)
    # Always cover the core. On two frames the search latched onto a 6 px speck and the
    # patch came to 44 px where neighbouring frames needed 400, so the mark stayed on
    # screen at the exact position the detector had reported it. A small guaranteed disc
    # costs nothing on fabric and closes that gap.
    sel = ((sel > 0) | (rad <= 7.0)).astype(np.uint8)
    sb = sel > 0
    rb = float(np.sqrt(((np.where(sb)[0] - cy) ** 2 + (np.where(sb)[1] - cx) ** 2).max())) + 1.0

    # Is the thing we are about to erase a mark, or a corner of the room behind her?
    # Where a chain walks off the garment onto its outline the bright thing at the spot
    # IS the wall, and no threshold makes that false: raise the bar and some corner of
    # wall separates and closes, and the patch lays fabric over the doorframe (f156 of
    # 7596863653081550093, a dark lobe out of her hip). But a mark lying AGAINST that
    # same wall must still be erased -- f152 to f155 of the same video, where refusing
    # left the glyph on screen. The two differ in level, not in geometry: a mark is
    # brighter than the wall it abuts, a corner of wall is the wall. So compare what we
    # chose against the big bright mass it is touching.
    big = np.zeros((wh, ww), bool)
    for k in range(1, npos):
        c = lpos == k
        if (c & rim).any() and c.sum() >= 150:
            big |= c
    if info is not None and sel.sum():
        if big.any():
            near_big = cv2.dilate(sel, np.ones((3, 3), np.uint8), 2) > 0
            if (near_big & big).any():
                lev_sel = float(np.median(gray[sel > 0]))
                lev_big = float(np.median(gray[big]))
                # Level alone is not enough. A white glyph on a white hoodie is no
                # brighter than the hoodie, and refusing on level left the sparkle on
                # screen for f72-f74 of 7605793583781645582. Ask the other question too,
                # and the direct one: is there anything MARK-SHAPED here? A glyph is a
                # small bright thing against its own surroundings, so it stands up under
                # a top-hat; a corner of a flat doorframe does not stand up under
                # anything. Refuse only when both say no.
                th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT,
                                      cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
                peak = float(th[sel > 0].max())
                if lev_sel <= lev_big + 8.0 and peak < 12.0:
                    info['of_the_wall'] = True

    # What gets erased must be mark-shaped, whatever size it came out.
    #
    # Size cannot decide this. The printed figure on 7625474586288721182 runs to about
    # 60 px with its strokes fused to a crease; the door panel that closed inside a
    # widened window at f154 of 7596863653081550093, and came out as a black rectangle
    # laid over the doorframe, is the same order. Nor can level: a white sparkle against
    # a white hoodie is no brighter than the hoodie, and judging on level alone put that
    # sparkle back on screen at f73 of 7605793583781645582.
    #
    # Structure decides it. A mark is small bright strokes, so it stands up under a
    # top-hat along its whole length; a door panel and the body of a hoodie do not stand
    # up anywhere. So cut the selection down to where the structure is -- all of it, not
    # the piece nearest the centre, or a glyph loses its outer strokes -- and refuse the
    # spot when no part of it stands up at all.
    th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    if info is not None and sel.sum():
        inside = th[sel > 0]
        bar = max(10.0, 0.40 * float(inside.max()))
        strong = cv2.morphologyEx(((sel > 0) & (th >= bar)).astype(np.uint8),
                                  cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        ns_, ls_ = cv2.connectedComponents(strong)
        keep = np.zeros((wh, ww), bool)
        kp, kd = 0, 1e9
        for k in range(1, ns_):
            ky_, kx_ = np.where(ls_ == k)
            if len(ky_) < 5:
                continue
            dd = float(np.sqrt(((ky_ - cy) ** 2 + (kx_ - cx) ** 2).min()))
            if dd < kd:
                kd, kp = dd, k
        if kp and kd <= 14.0:
            keep = ls_ == kp
            for _ in range(4):
                ky_, kx_ = np.where(keep)
                reach = max(0.8 * max(float(ky_.max() - ky_.min()),
                                      float(kx_.max() - kx_.min())), 7.0)
                grew = False
                for k in range(1, ns_):
                    c_ = ls_ == k
                    if c_.sum() < 5 or (c_ & keep).any():
                        continue
                    cy_, cx_ = np.where(c_)
                    d2 = ((cy_[:, None] - ky_[None, :]) ** 2
                          + (cx_[:, None] - kx_[None, :]) ** 2).min()
                    if float(np.sqrt(d2)) <= reach:
                        keep |= c_
                        grew = True
                if not grew:
                    break
            sel = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2)
            sel = ((sel > 0) | (rad <= 6.0)).astype(np.uint8)
            sb = sel > 0
            rb = float(np.sqrt(((np.where(sb)[0] - cy) ** 2
                                + (np.where(sb)[1] - cx) ** 2).max())) + 1.0
        else:
            info['of_the_wall'] = True

    # The fill has to be the fabric the mark is printed ON, and a collar median is not
    # that. Where the mark lies against hair, a seam or a bright background the collar
    # holds two materials, the median falls between them, and the fit lays down a colour
    # that belongs to neither: at f234 of 7705915796551126302 the sparkle sat among dark
    # hair strands and its patch came out a grey-brown blob on beige leggings -- the logo
    # gone and something just as visible in its place.
    #
    # Two properties separate garment from clutter without naming the clutter. Fabric is
    # the DENSEST colour in the ring immediately around the mark, because the mark is
    # printed on it. And fabric is SMOOTH, while hair, seams, edges and background
    # detail carry high local variance. So: seek the mode of the near collar, then keep
    # only the pixels near that mode which are also locally flat. Mode, not median --
    # a median is pulled by whatever shares the ring, which is the whole failure.
    lum = win @ W3
    m1 = cv2.GaussianBlur(lum, (0, 0), 2.0)
    loc_sd = np.sqrt(np.clip(cv2.GaussianBlur(lum * lum, (0, 0), 2.0) - m1 * m1, 0, None))

    near = (rad > rb + 1.0) & (rad <= rb + 6.0)
    if near.sum() < 25:
        near = (rad > rb + 1.0) & (rad <= rb + 10.0)
    nv = lum[near]
    mode = float(np.median(nv))
    for _ in range(12):                      # mean shift: walk to the densest band
        w = np.abs(nv - mode) <= 14.0
        if w.sum() < 8:
            break
        nm = float(nv[w].mean())
        if abs(nm - mode) < 0.25:
            mode = nm
            break
        mode = nm
    inb = np.abs(nv - mode) <= 14.0
    spread = float(np.median(np.abs(nv[inb] - mode))) + 1.0 if inb.any() else 4.0

    # A spot that has drifted onto the silhouette -- fabric one side, the room the other
    # -- must not be painted: at f156 of 7596863653081550093 it put a dark lobe on a
    # white doorframe, sticking out of her hip. The test for that is NOT "two materials
    # in the collar", which is also true of a mark sitting near a garment's edge, and
    # refusing those left a white tag on screen for twelve frames of
    # 7684441851658538271. It is whether the bright thing being erased is BOUNDED. A
    # mark closes; a doorframe runs out of every window you open. The caller decides it
    # from the spill reading above.

    collar = (rad > rb + 1.0) & (rad <= rb + 13.0)
    if collar.sum() < 40:
        collar = (rad > rb + 1.0) & (rad <= rb + 18.0)
    sd_ref = float(np.median(loc_sd[collar])) if collar.any() else 2.0
    sel_c = collar & (np.abs(lum - mode) <= max(4.0 * spread, 9.0)) \
                   & (loc_sd <= max(1.6 * sd_ref, 3.0))
    if sel_c.sum() < 30:                     # flatness was too strict for this fabric
        sel_c = collar & (np.abs(lum - mode) <= max(5.0 * spread, 14.0))
    if sel_c.sum() < 20:                     # nothing agrees; fall back to the whole ring
        sel_c = collar

    vals = win[sel_c]
    ry, rx = dy[sel_c], dx[sel_c]
    mode_bgr = np.median(vals, 0).astype(np.float32)
    A = np.stack([np.ones_like(rx), rx, ry], 1)
    try:
        coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    except np.linalg.LinAlgError:
        coef = np.stack([vals.mean(0), np.zeros(3, np.float32), np.zeros(3, np.float32)])
    plane = np.stack([np.ones_like(dx), dx, dy], -1) @ coef
    # never let the fit run away from the fabric it was measured on
    lo, hi = vals.min(0) - 12.0, vals.max(0) + 12.0
    plane = np.clip(plane, lo, hi)
    # Last guard. However the fit came out, what lands on the mark must read as the
    # fabric beside it; a gradient fitted across a ring that still holds some clutter
    # can tilt far enough to show. If the painted pixels have drifted off the mode by
    # more than a fold's worth of shading, drop the gradient and lay down flat fabric.
    if sb.any():
        drift = abs(float((plane[sb] @ W3).mean()) - mode)
        if drift > 11.0:
            plane = np.broadcast_to(mode_bgr, plane.shape).astype(np.float32).copy()

    base = cv2.GaussianBlur(win, (0, 0), 2.0)
    resid = (win - base)[sel_c]
    sigma = float(np.clip((float(np.std(resid)) if resid.size else 2.0) * 0.7, 0.5, 3.2))

    # A flat fill is right only when the mark sits on ONE surface. Decide which case
    # this is by where the non-fabric lies, not by how much of it there is.
    #
    # At a garment edge the clutter -- a wall, a leg, the other thigh -- fills one
    # contiguous arc of the ring, and a gradient fitted on the fabric side covers the
    # mark with no trace. That case is common and the plane fit handles it well: in the
    # ring around a mark at a magenta garment's edge the clutter is 42% of the pixels
    # but a single arc, and inpainting there leaves a pale smudge the plane does not.
    #
    # When hair, strands, a seam or a print CROSS the mark, the clutter appears in two
    # or more separate arcs: structure runs through the hole and carries on out the far
    # side. No flat patch can be right there, because the eye is matching the structure
    # across the gap, not the colour. Navier-Stokes inpainting continues that structure
    # inward, which is exactly what is wanted and exactly what it is bad at on plain
    # fabric. Hence the branch. On 7705915796551126302 the sparkle lay in a gap between
    # hair strands: clutter 55%, two arcs, and the plane fit left a grey-brown blob on
    # beige leggings -- the logo gone and something just as visible in its place.
    #
    # The decision is about the SCENE, so it gets its own reading of the fabric from a
    # fixed ring, not the collar mode the fill uses. They disagree exactly where it
    # matters: where the near collar is mostly hair, the collar mode IS hair, and then
    # "not the mode" marks the fabric instead of the clutter and the arcs come out of
    # the wrong set. One frame in the middle of the hair run stayed a blob that way.
    ring = (rad > 14.0) & (rad <= 30.0)
    arcs, clut = 0, 0.0
    if ring.sum() > 40:
        rv = lum[ring]
        rm = float(np.median(rv))
        for _ in range(12):
            w = np.abs(rv - rm) <= 14.0
            if w.sum() < 8:
                break
            nm = float(rv[w].mean())
            if abs(nm - rm) < 0.25:
                rm = nm
                break
            rm = nm
        rinb = np.abs(rv - rm) <= 14.0
        rsp = float(np.median(np.abs(rv[rinb] - rm))) + 1.0 if rinb.any() else 4.0
        bad = np.abs(lum - rm) > max(4.0 * rsp, 12.0)
        clut = float(bad[ring].mean())
        NB = 24
        abin = ((np.arctan2(dy, dx) + np.pi) / (2.0 * np.pi) * NB).astype(int) % NB
        tot = np.bincount(abin[ring], minlength=NB).astype(float)
        hit = np.bincount(abin[ring & bad], minlength=NB).astype(float)
        occ = np.divide(hit, np.maximum(tot, 1.0)) > 0.45
        arcs = 1 if occ.all() else int(sum(1 for i in range(NB) if occ[i] and not occ[i - 1]))

    soft = cv2.GaussianBlur(sb.astype(np.float32), (0, 0), 1.8)
    if soft[sb].size:
        soft = np.clip(soft / max(float(soft[sb].min()), 1e-6), 0.0, 1.0)

    # Never repaint a pixel that is not made of what the mark is sitting ON. Where the
    # mark lies near a silhouette -- black leggings against a white top on
    # 7618359682209533198 -- the soft falloff reaches across the boundary, and whatever
    # is filled there is wrong by construction: it is a blend of two materials that do
    # not meet in the frame. The result ate a bite out of the garment's edge and left a
    # grey smudge, which the audit flagged before the eye did. The mark itself must still
    # be painted wherever it lies, so it is exempt; everything else keeps its pixels
    # unless it looks like home. The tolerance is loose on purpose, so ordinary shading
    # across fabric is still fair game and only a real jump in material is spared.
    # The selected blob is normally allowed through this mask whatever its colour -- it
    # is the mark, and the mark is not made of fabric. But where a spot sits on the
    # silhouette the blob reaches into the room behind her, and letting it through writes
    # fabric out over the wall: a dark bump pushing off her hip into a white doorframe at
    # f154 to f156 of 7596863653081550093. The room is already identified: it is the big
    # bright mass that runs out of every window. Do not hand it the escape.
    fab = np.abs(lum - mode) <= max(4.0 * spread, 25.0)
    # The selected blob is normally allowed through this mask whatever its colour -- it
    # is the mark, and the mark is not made of fabric. But where a spot sits on the
    # silhouette the blob reaches into the room behind her, and letting it through writes
    # fabric out over the wall: a dark bump pushing off her hip into a white doorframe at
    # f154 to f156 of 7596863653081550093. A mark is an island -- not-fabric with fabric
    # all round it. The room is not: it runs off the edge of any window you open. So let
    # the blob through only where it is not continuous with the window's border.
    room = np.zeros((wh, ww), bool)
    nf, lnf = cv2.connectedComponents((~fab).astype(np.uint8))
    edge = np.zeros((wh, ww), bool)
    edge[0, :] = edge[-1, :] = True
    edge[:, 0] = edge[:, -1] = True
    for k in range(1, nf):
        c = lnf == k
        if (c & edge).any():
            room |= c
    # ...unless the blob pixel is itself mark-shaped. A white sparkle lying on the hem of
    # a white hoodie is continuous with the hoodie, which runs off the window like any
    # room does, and the island rule alone put that sparkle back on screen at f70-f72 of
    # 7605793583781645582. The sparkle stands up under a top-hat; the hoodie it lies on
    # and the doorframe both do not. Structure settles what continuity cannot.
    home = fab | (sb & (~room | (th >= 12.0)))
    # Blurred, not hard. A hard mask punches holes at a compressed edge and the patch
    # comes out speckled, which reads as an edit just as surely as a smudge does.
    soft = soft * np.clip(cv2.GaussianBlur(home.astype(np.float32), (0, 0), 1.6) * 1.6, 0.0, 1.0)
    soft = soft[..., None]

    # Which fill is right is a property of the frame, not of a rule about the frame.
    # Deciding it by counting arcs of clutter got the hair frames of 7705915796551126302
    # right at f234 and wrong at f250, where the smooth inpaint left a pale blob among
    # the strands -- a patch that reads as an edit just as plainly as the mark did. So
    # build both candidates and KEEP THE ONE THAT SHOWS LEAST. The test is the one the
    # eye applies: after filling, does the patch stand out from the ring of real pixels
    # just outside it, in level and in texture? Whichever answers no is the fill.
    mk = cv2.dilate((sb * 255).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3)
    cands = [plane, cv2.inpaint(win.astype(np.uint8), mk, 5, cv2.INPAINT_NS).astype(np.float32)]
    if sb.sum() >= 150:
        cands.append(_harmonic(win, sb))

    ring = (rad > rb + 1.0) & (rad <= rb + 7.0)
    if ring.sum() >= 12 and sb.sum() >= 4:
        rl = (ring_lum := lum[ring])
        rmed, rstd = float(np.median(rl)), float(rl.std())
        best, bscore = None, None
        for cf in cands:
            cl = (cf[..., 0] * 0.114 + cf[..., 1] * 0.587 + cf[..., 2] * 0.299)[sb]
            # level: how far the patch sits from the surrounding level, in ring sigmas
            # texture: how much flatter the patch is than its surroundings
            lev = abs(float(np.median(cl)) - rmed) / max(rstd, 3.0)
            tex = max(0.0, rstd - float(cl.std())) / max(rstd, 3.0)
            # How much flatness costs depends on how much of it there is. Over a small
            # sparkle a flat fill is invisible; over the 578 px the printed figure at
            # f15 of 7625474586288721182 covers, a flat disc laid across a crease reads
            # as a pale panel even when its level is right. So weight the texture term
            # by the area being filled, which leaves every small patch judged as before.
            sc = lev + (0.5 + min(1.5, sb.sum() / 300.0)) * tex
            if bscore is None or sc < bscore:
                best, bscore = cf, sc
        fill = best
    else:
        fill = plane
    fill = fill + rng.normal(0.0, sigma, fill.shape).astype(np.float32)

    out = img.copy()
    out[y0:y1, x0:x1] = np.clip(win * (1.0 - soft) + fill * soft, 0, 255).astype(np.uint8)
    return out

def anchors(src, seeds, window=None, leash=None):
    """Pass 1: every frame where the mark is CONFIRMED by template match.

    Deliberately strict. A frame it cannot confirm is not evidence the mark is gone --
    it is usually motion blur or the fabric folding -- so pass 2 fills those in. Getting
    this wrong in the other direction is worse: a loose gate followed a knuckle.
    """
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        return {}, 0
    seed_at = {}
    for s in seeds:
        for f in range(int(s['f0']), int(s['f1']) + 1):
            seed_at.setdefault(f, (int(s['x']), int(s['y'])))
    w0, w1 = (window if window else (0, 10 ** 9))
    home = (seeds[0]['x'], seeds[0]['y']) if (leash and seeds) else None
    found, last, miss, fi = {}, None, 0, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        hit = None
        if fi < w0 or fi > w1:
            fi += 1
            continue
        if last is not None:
            hit = find_in_window(img, last[0], last[1], NCC_KEEP)
        if hit is None and fi in seed_at:
            sx, sy = seed_at[fi]
            hit = find_in_window(img, sx, sy, NCC_ACQUIRE)
        # A leash keeps the track near where the mark was SEEN. Without one it walked
        # off onto a skirting board and a trainer, which are the strongest straight
        # bright edges in a room and pass every surround test a flat garment does.
        if hit and home is not None:
            if math.hypot(hit[0] - home[0], hit[1] - home[1]) > leash:
                hit = None
        if hit:
            found[fi] = (hit[0], hit[1])
            last, miss = (hit[0], hit[1]), 0
        elif last is not None:
            miss += 1
            if miss > MAX_INTERP:
                last, miss = None, 0
        fi += 1
    cap.release()
    return found, fi


def runs_of(found, max_gap=20):
    """Group confirmed frames into spans, so each can be judged on its own.

    One video can hold a true span and a false one -- the mark on the leggings early,
    a trainer's bright edge late -- and no score I have separates them reliably. So the
    spans get shown and accepted by eye rather than guessed at.
    """
    if not found:
        return []
    ks = sorted(found)
    out, cur = [], [ks[0]]
    for a, b in zip(ks, ks[1:]):
        if b - a <= max_gap:
            cur.append(b)
        else:
            out.append(cur); cur = [b]
    out.append(cur)
    return [{'f0': r[0], 'f1': r[-1], 'n': len(r)} for r in out]


def fill(found, total):
    """Pass 2 plan: a position for every frame the mark is physically present in.

    If it is confirmed at f10 and again at f26 it was on the garment at f18 too, however
    blurred -- so interpolate between confirmations instead of skipping. The first render
    skipped them and left the logo legible on exactly those frames.
    """
    if not found:
        return {}
    ks = sorted(found)
    plan = dict(found)
    for a, b in zip(ks, ks[1:]):
        gap = b - a
        if gap <= 1 or gap > MAX_INTERP:
            continue
        (xa, ya), (xb, yb) = found[a], found[b]
        for i in range(1, gap):
            t = i / float(gap)
            plan[a + i] = (int(round(xa + (xb - xa) * t)), int(round(ya + (yb - ya) * t)))
    for e in range(1, EDGE_COAST + 1):                     # a few frames either side
        if ks[0] - e >= 0:
            plan.setdefault(ks[0] - e, found[ks[0]])
        if ks[-1] + e < total:
            plan.setdefault(ks[-1] + e, found[ks[-1]])
    return plan


def process(src, dst, seeds, crf=16, preview=None, keep_runs=None, window=None, leash=None):
    found, total = anchors(src, seeds, window, leash)
    if keep_runs is not None:
        rs = runs_of(found)
        ok_f = set()
        for i, r in enumerate(rs):
            if i in keep_runs:
                ok_f.update(f for f in found if r['f0'] <= f <= r['f1'])
        found = {f: found[f] for f in ok_f}
    plan = fill(found, total)
    if not plan:
        return {'frames': total, 'edited': 0, 'confirmed': 0, 'note': 'nothing confirmed'}

    cap = cv2.VideoCapture(src)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    tmp = dst + '.video.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
           '-s', '%dx%d' % (W, H), '-r', '%.5f' % fps, '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
           '-pix_fmt', 'yuv420p', tmp]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    rng = np.random.default_rng(1234)
    edited, fi, shots = 0, 0, []
    want = sorted(plan)
    pick = set(want[::max(1, len(want) // 6)][:6])
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in plan:
            x, y = plan[fi]
            if preview and fi in pick:
                shots.append((fi, img.copy(), x, y))
            img = erase(img, x, y, rng)
            edited += 1
        pipe.stdin.write(img.tobytes())
        fi += 1
    cap.release()
    pipe.stdin.close()
    pipe.wait()

    mux = ['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', src,
           '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'copy', '-c:a', 'copy',
           '-shortest', dst]
    subprocess.run(mux, check=False)
    if os.path.exists(tmp):
        os.remove(tmp)
    if preview and shots:
        tiles = []
        cap2 = cv2.VideoCapture(dst)
        for f, before, x, y in shots:
            cap2.set(cv2.CAP_PROP_POS_FRAMES, f)
            ok, after = cap2.read()
            if not ok:
                continue
            R = 60
            b = before[max(0, y - R):y + R, max(0, x - R):x + R]
            a = after[max(0, y - R):y + R, max(0, x - R):x + R]
            if b.size == 0 or a.size == 0:
                continue
            b = cv2.resize(b, (200, 200), interpolation=cv2.INTER_NEAREST)
            a = cv2.resize(a, (200, 200), interpolation=cv2.INTER_NEAREST)
            tag = 'f%d%s' % (f, '' if f in found else ' interp')
            cv2.putText(b, tag, (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
            cv2.putText(a, 'after', (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
            tiles.append(np.vstack([b, a]))
        cap2.release()
        if tiles:
            cv2.imwrite(preview, np.hstack(tiles))
    return {'frames': total, 'edited': edited, 'confirmed': len(found)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--tracks', required=True, help='glyph_track.json')
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--preview')
    ap.add_argument('--mask-r', type=int, default=15)
    ap.add_argument('--survey', help='write a sheet of one crop per confirmed run and stop')
    ap.add_argument('--runs', help='comma-separated run indices to erase (from --survey)')
    ap.add_argument('--window', help='f0:f1 -- only look inside this frame range')
    ap.add_argument('--leash', type=float, help='px the track may stray from the seed')
    a = ap.parse_args()
    vid = os.path.splitext(os.path.basename(a.video))[0]
    d = {r['video_id']: r for r in json.load(open(a.tracks))}
    r = d.get(vid) or {}
    seeds = [t for t in (r.get('tracks') or [])]
    if not seeds:
        print('no track for', vid)
        return
    globals()['MASK_R'] = a.mask_r
    win = None
    if a.window:
        p = a.window.split(':'); win = (int(p[0]), int(p[1]))
    if a.survey:
        found, total = anchors(a.video, seeds, win, a.leash)
        rs = runs_of(found)
        cap = cv2.VideoCapture(a.video)
        tiles = []
        for i, r in enumerate(rs):
            mid = (r['f0'] + r['f1']) // 2
            fr = min(sorted(found), key=lambda f: abs(f - mid))
            x, y = found[fr]
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
            ok, img = cap.read()
            if not ok:
                continue
            R = 52
            c = cv2.resize(img[max(0, y - R):y + R, max(0, x - R):x + R], (170, 170),
                           interpolation=cv2.INTER_NEAREST)
            cv2.putText(c, '#%d f%d-%d' % (i, r['f0'], r['f1']), (3, 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            cv2.putText(c, 'n=%d' % r['n'], (3, 164), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                        (0, 255, 255), 1)
            tiles.append(c)
        cap.release()
        if tiles:
            cv2.imwrite(a.survey, np.hstack(tiles))
        print(json.dumps({'video': vid, 'runs': rs}))
        return
    keep = None
    if a.runs:
        keep = set(int(z) for z in a.runs.split(',') if z.strip() != '')
    res = process(a.video, a.out, seeds, a.crf, a.preview, keep_runs=keep)
    print(vid, res)


if __name__ == '__main__':
    main()
