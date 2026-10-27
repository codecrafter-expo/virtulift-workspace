"""Fit the hang tag as a quadrilateral, per frame, from its colour.

The tag is a saturated green card; the creator's sweatshirt is also green but
far less saturated (S around 19 against the card's 60-130), so saturation
separates them and the sweatshirt's own lettering is never touched.

Returns the card as four ordered corners rather than a bounding box, because the
card is held at an angle and tumbles: a box cannot carry the rotation or the
perspective, and artwork placed by box coordinates slides off the card as soon
as it tilts.
"""
import numpy as np, cv2

H_LO, H_HI, S_MIN, V_LO = 33, 92, 46, 45


def card_blob(f, min_area=1500):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = ((H >= H_LO) & (H <= H_HI) & (S >= S_MIN) & (V >= V_LO)).astype(np.uint8)
    if green.sum() < min_area:
        return None
    # Parts of the card blow out to near-white under the ring light, and a
    # saturation test drops them: the quad then stops at the highlight and both
    # the blanking and the new printing cover only half the card. So grow the
    # card into pale regions that are CONTIGUOUS with green, which keeps the
    # highlight and still excludes skin and the sweatshirt (neither touches a
    # saturated-green run of this size).
    pale = ((V >= 150) & (S < S_MIN)).astype(np.uint8)
    # Only absorb pale pixels WITHIN a short distance of green. An unbounded
    # merge let the card join the creator's sage sweatshirt - also greenish,
    # also sometimes bright - and the replacement printing landed on her chest.
    near = cv2.distanceTransform(1 - green, cv2.DIST_L2, 3) <= 25
    cand = ((green > 0) | ((pale > 0) & near)).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(cand, 8)
    best, best_score = None, 0.0
    for i in range(1, n):
        sel = lab == i
        a = int(sel.sum())
        if a < min_area:
            continue
        if green[sel].sum() < 0.25 * a:
            continue
        cnts, _ = cv2.findContours(sel.astype(np.uint8), cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            continue
        (_, _), (rw, rh), _ = cv2.minAreaRect(max(cnts, key=cv2.contourArea))
        if rw < 1 or rh < 1:
            continue
        # the tag is a compact rectangle, taller than wide; a garment is neither
        fill = a / (rw * rh)
        ar = min(rw, rh) / max(rw, rh)
        if fill < 0.62 or ar < 0.22 or ar > 0.95:
            continue
        if a > 0.33 * f.shape[0] * f.shape[1]:
            continue
        if a > best_score:
            best, best_score = sel, a
    m = best.astype(np.uint8) if best is not None else green
    # the white printing punches holes in the card; close them so the card is one piece
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((27, 27), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[i, cv2.CC_STAT_AREA] < min_area:
        return None
    return (lab == i).astype(np.uint8)


def order_quad(p):
    """Order 4 points as top-left, top-right, bottom-right, bottom-left."""
    p = np.array(p, np.float32).reshape(-1, 2)
    c = p.mean(axis=0)
    ang = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])
    p = p[np.argsort(ang)]                       # counter-clockwise from -pi
    # rotate so the first point is the one closest to the top-left
    k = int(np.argmin(p[:, 0] + p[:, 1]))
    p = np.roll(p, -k, axis=0)
    # ensure clockwise ordering tl, tr, br, bl
    # (2-D cross product written out: numpy 2 removed the 2-vector form)
    a, b = p[1] - p[0], p[2] - p[0]
    if a[0] * b[1] - a[1] * b[0] < 0:
        p = p[[0, 3, 2, 1]]
    return p


def card_quad(f, min_area=1500):
    """Four corners of the card, or None. Falls back to the oriented rect when the
    contour is too chewed up by occlusion to approximate as a clean quad."""
    blob = card_blob(f, min_area)
    if blob is None:
        return None, None
    cnts, _ = cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None, None
    c = max(cnts, key=cv2.contourArea)
    peri = cv2.arcLength(c, True)
    quad = None
    for eps in (0.02, 0.03, 0.045, 0.06, 0.08):
        ap = cv2.approxPolyDP(c, eps * peri, True)
        if len(ap) == 4:
            quad = ap.reshape(-1, 2).astype(np.float32)
            break
    how = "quad"
    if quad is None:
        quad = cv2.boxPoints(cv2.minAreaRect(c)).astype(np.float32)
        how = "rect"
    return order_quad(quad), how
