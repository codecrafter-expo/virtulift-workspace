"""Blank the printing off the hang tag, leaving the tag itself.

The tag is a green card carrying the wordmark and the figure glyph in white.
Masking the whole card would leave an obvious rectangle; removing the printing
and repairing from the card's own colour leaves a plain green hang tag, which is
what an unbranded garment would carry anyway.

Finding the printing took four attempts and the failures are the useful part:

  A fixed brightness threshold ("white is much brighter than green") fails on a
  bright card, where the card sits only a few levels under its own printing.
  A saturation threshold does better but still needs a per-frame constant.

  Otsu over the card fails differently: the card has a lighting gradient, so the
  two classes it finds are the lit and shaded halves of the card, and the mask
  swallows half the tag.

  What works is a white top-hat. The printing is thin bright strokes on a
  smoothly varying card, so an opening wider than a stroke erases the printing
  and keeps the card; the difference is the printing alone, gradient removed.
  Otsu is then safe ON THE TOP-HAT, and a fraction of its level is taken because
  Otsu splits stroke cores from card while the anti-aliased skirts sit below
  that split - and leaving the skirts is what keeps a word faintly readable.

  The kernel is sized to the stroke, not the card. Sized to the card it reaches
  70px, opens away the gradient too, and the mask swells again.

Repair is not inpainting. Telea propagates inward from the mask boundary, and
the boundary IS the letter edge, so every stroke gets re-drawn smeared. A
near-uniform card needs its colour field rebuilt instead: seed the masked pixels
from the card around them and relax with a few large blurs, which follows the
card's lighting without reproducing what was printed on it.

clean() edits the frame in place and returns the pixel count it repaired, so a
caller can tell a real repair from a silent no-op.
"""
import numpy as np, cv2

H_LO, H_HI, S_MIN = 33, 92, 46


def _card(sub):
    """The card as a filled rectangle, not as the pixels that happened to read
    green.

    A colour test alone returns a ragged strip: wherever the card is lit hard
    its saturation collapses and those pixels drop out, and the printing that
    sits on the bright side then falls outside the region being searched - which
    is exactly how a mask ends up erasing "ra" and leaving "Hala". The card is a
    rectangle, so fit one to the green that WAS found and fill it; that recovers
    the blown parts without lowering the colour gate onto the creator's
    (much less saturated) green sweatshirt.
    """
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    H, S = hsv[:, :, 0], hsv[:, :, 1]
    g = ((H >= H_LO) & (H <= H_HI) & (S >= S_MIN)).astype(np.uint8)
    if g.sum() < 0.04 * g.size:
        return None
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    nlab, lab, stats, _ = cv2.connectedComponentsWithStats(g, 8)
    if nlab < 2:
        return None
    j = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    comp = (lab == j).astype(np.uint8)
    pts = cv2.findNonZero(comp)
    rect = cv2.minAreaRect(pts)
    (rw, rh) = rect[1]
    if min(rw, rh) < 10:
        return comp
    # only trust the fit when the green really is most of that rectangle;
    # otherwise the strip is some other green thing and filling it would spread
    if comp.sum() < 0.45 * rw * rh:
        return comp
    filled = np.zeros(comp.shape, np.uint8)
    cv2.fillConvexPoly(filled, np.int32(cv2.boxPoints(rect)), 1)
    return filled


def _rebuild(src, m):
    """Rebuild the card's colour field under the mask.

    The relaxation kernels have to be scaled to the HOLE, not fixed. A word
    spans a couple of hundred pixels, and with fixed 35px blurs the surrounding
    card never reaches the middle in a few passes: the seed colour survives
    there as a flat patch a shade off the card, which reads as a ghost of the
    word that was removed.
    """
    keep = ~m
    if keep.sum() < 30:
        return src
    ring = cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8), 2).astype(bool) & keep
    seed = np.median(src[ring], axis=0) if ring.sum() >= 30 else np.median(src[keep], axis=0)
    ys, xs = np.where(m)
    span = max(xs.max() - xs.min(), ys.max() - ys.min()) + 1
    out = src.copy()
    out[m] = seed
    k = int(np.clip(span * 0.9, 25, 301)) | 1
    while k >= 9:
        blur = cv2.GaussianBlur(out, (0, 0), k / 3.0)
        out[m] = blur[m]          # the hole relaxes; real card stays put
        k = (k // 2) | 1
    return out


def clean(f, card_box, text_box=None, rng=None):
    """card_box locates the tag; text_box, from OCR when available, guarantees
    the wordmark is covered even where contrast is too low for the top-hat."""
    h, w = f.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in card_box]
    pad = int(max(x1 - x0, y1 - y0) * 0.25) + 8
    wx0, wy0 = max(0, x0 - pad), max(0, y0 - pad)
    # reach further below than above: when the box came from OCR it brackets the
    # wordmark and the glyph hangs beneath it, outside a symmetric pad
    wx1, wy1 = min(w, x1 + pad), min(h, y1 + pad + int((y1 - y0) * 0.9))
    sub = f[wy0:wy1, wx0:wx1]
    if sub.shape[0] < 14 or sub.shape[1] < 14:
        return 0
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    S, V = hsv[:, :, 1], hsv[:, :, 2]

    card = _card(sub)
    if card is None:
        # Card blown out past any colour test. Fall back to the located box -
        # but reach well below it, because when that box came from OCR it
        # brackets the WORDMARK, and the figure glyph sits underneath. Stopping
        # at the word removes the name and leaves the logo.
        bh_ = y1 - y0
        fy1 = min(h, y1 + int(bh_ * 1.6))
        fx0, fx1 = max(0, x0 - int((x1 - x0) * 0.15)), min(w, x1 + int((x1 - x0) * 0.15))
        card = np.zeros(V.shape, np.uint8)
        card[max(0, y0 - wy0):max(0, fy1 - wy0), max(0, fx0 - wx0):max(0, fx1 - wx0)] = 1
    # drop the rim: the card's lit edge is bright and unsaturated too, and
    # repairing it would eat the card's own outline
    inner = cv2.erode(card, np.ones((9, 9), np.uint8), 2).astype(bool)

    if text_box is not None:
        # Guarantee the wordmark is inside the searched region. Where the card
        # is lit hard its saturation collapses, the colour test returns a ragged
        # sliver, and the erode shrinks that further - on some frames the region
        # covered under a fifth of the word, so the top-hat never saw the rest
        # and "Hala" shipped while "ra" was repaired. The reader found the word;
        # trust it about where the word is.
        tx0, ty0, tx1, ty1 = [int(q) for q in text_box]
        th_ = ty1 - ty0
        gy1 = min(h, ty1 + int(th_ * 1.25))       # reach the glyph beneath it
        zone = np.zeros(inner.shape, bool)
        zone[max(0, ty0 - wy0):max(0, gy1 - wy0),
             max(0, tx0 - wx0):max(0, tx1 - wx0)] = True
        inner |= zone

    if inner.sum() < 60:
        return 0

    wn = V.astype(np.float32) * (255.0 - S.astype(np.float32)) / 255.0
    ys, xs = np.where(inner)
    k = int(np.clip(min(xs.max() - xs.min(), ys.max() - ys.min()) * 0.30, 13, 35)) | 1
    op = cv2.morphologyEx(wn, cv2.MORPH_OPEN,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    th = wn - op
    v = th[inner]
    t, _ = cv2.threshold(np.uint8(np.clip(v, 0, 255)), 0, 255,
                         cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # Take a low fraction of Otsu's level. Bare card has near-zero top-hat
    # response once its gradient is opened away, so a low bar costs only
    # speckle - which a component-size filter removes - while a high bar leaves
    # faint printing on the washed-out frames. Filling the OCR box outright was
    # tried instead and is worse: it masks a RECTANGLE, and the repaired
    # rectangle reads on the card as a patch even when the word is gone.
    t = float(np.clip(t * 0.42, 5, 26))
    m = ((th > t) & inner).astype(np.uint8)

    nlab, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(m.shape, bool)
    for j in range(1, nlab):
        if stats[j, cv2.CC_STAT_AREA] >= 22:
            keep |= (lab == j)
    m = keep.astype(np.uint8)
    if m.sum() < 12:
        return 0

    # dilate well past the stroke: what survives an exact mask is the stroke's
    # dark anti-aliased outline, which still traces the letter shape
    mu = cv2.dilate(m, np.ones((3, 3), np.uint8), 4).astype(bool)
    mu &= cv2.dilate(inner.astype(np.uint8), np.ones((3, 3), np.uint8), 1).astype(bool)
    mu = cv2.morphologyEx(mu.astype(np.uint8), cv2.MORPH_CLOSE,
                          np.ones((9, 9), np.uint8)).astype(bool)
    mu &= cv2.dilate(inner.astype(np.uint8), np.ones((3, 3), np.uint8), 1).astype(bool)
    if mu.sum() < 12 or (~mu).sum() < 60:
        return 0

    src = sub.astype(np.float32)
    out = _rebuild(src, mu)
    if rng is not None and (~mu).any():
        hp = src - cv2.GaussianBlur(src, (0, 0), 1.2)
        vv = hp[~mu]
        sg = float(np.clip(1.4826 * np.median(np.abs(vv - np.median(vv))), 0.3, 5.0))
        out = out + rng.normal(0, sg, out.shape) * mu[..., None]
    out = np.clip(out, 0, 255)
    a = cv2.GaussianBlur(mu.astype(np.float32), (0, 0), 1.5)
    a = np.clip(a * 2.0, 0, 1)[..., None]
    f[wy0:wy1, wx0:wx1] = (out * a + src * (1 - a)).astype(np.uint8)
    return int(mu.sum())
