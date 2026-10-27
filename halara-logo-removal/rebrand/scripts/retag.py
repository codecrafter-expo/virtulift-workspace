"""Replace the hang tag's printing with the Celeste L'Amour name and monogram.

Per frame: fit the card as a quad, blank the band the old printing occupied,
then warp the replacement artwork onto the same band through the same quad.

The blanking does not have to be perfect, which is the whole advantage of
rebranding over erasing: the new artwork lands on top of it and only the margin
around the type has to survive inspection. Erasing had to stand on its own and
left a readable ghost.

The card is rebuilt rather than inpainted. Telea propagates inward from the mask
boundary, and the boundary is the letter edge, so it redraws each stroke in
smeared form; a near-uniform card instead wants its own colour field restored,
which is what seeding from the surrounding card and relaxing does.

The new ink is shaded by the card's local brightness so it sits in the same
light as the rest of the card instead of reading as a flat white sticker.
"""
import numpy as np, cv2

BAND = (0.06, 0.28, 0.98, 0.72)          # u0, v0, u1, v1 of the printed area to replace
CAN = np.float32([[0, 0], [1, 0], [1, 1], [0, 1]])


def _rebuild(sub, m):
    """Card colour field under the mask: seed from the ring outside, then relax."""
    src = sub.astype(np.float32)
    keep = ~m
    if keep.sum() < 40:
        return src
    ring = cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8), 2).astype(bool) & keep
    seed = np.median(src[ring], axis=0) if ring.sum() >= 30 else np.median(src[keep], axis=0)
    out = src.copy()
    out[m] = seed
    for k in (41, 27, 17, 11):
        blur = cv2.GaussianBlur(out, (0, 0), k / 3.0)
        out[m] = blur[m]
    return out


def apply(frame, quad, art, card_blob=None, rng=None, feather=1.4):
    """Blank the old printing inside `quad` and composite `art` over it.
    Returns the number of pixels repaired, 0 if nothing was done."""
    H, W = frame.shape[:2]
    CH, CW = art.shape[:2]
    M = cv2.getPerspectiveTransform(CAN, quad)

    u0, v0, u1, v1 = BAND
    band = np.float32([[[u0, v0]], [[u1, v0]], [[u1, v1]], [[u0, v1]]])
    bq = cv2.perspectiveTransform(band, M).reshape(-1, 2)
    x0 = max(0, int(np.floor(bq[:, 0].min())) - 24)
    y0 = max(0, int(np.floor(bq[:, 1].min())) - 24)
    x1 = min(W, int(np.ceil(bq[:, 0].max())) + 24)
    y1 = min(H, int(np.ceil(bq[:, 1].max())) + 24)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return 0

    mask = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(mask, bq.astype(np.int32), 255)
    if card_blob is not None:
        # never repair or print off the card: fingers and hair cross it constantly
        on = cv2.dilate(card_blob, np.ones((5, 5), np.uint8), 1)
        mask = cv2.bitwise_and(mask, on * 255)
    sub_m = mask[y0:y1, x0:x1].astype(bool)
    if sub_m.sum() < 30:
        return 0

    sub = frame[y0:y1, x0:x1]
    src = sub.astype(np.float32)
    card = _rebuild(sub, sub_m)
    if rng is not None and (~sub_m).any():
        hp = src - cv2.GaussianBlur(src, (0, 0), 1.2)
        v = hp[~sub_m]
        sg = float(np.clip(1.4826 * np.median(np.abs(v - np.median(v))), 0.3, 5.0))
        card = card + rng.normal(0, sg, card.shape) * sub_m[..., None]

    # warp the artwork into the same frame region
    Ms = M.copy()
    Ms = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64) @ Ms
    S = np.array([[1.0 / CW, 0, 0], [0, 1.0 / CH, 0], [0, 0, 1]], np.float64)
    warped = cv2.warpPerspective(art, (Ms @ S).astype(np.float32), (x1 - x0, y1 - y0),
                                 flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0))
    aa = warped[..., 3].astype(np.float32) / 255.0
    aa *= sub_m.astype(np.float32)                      # keep the print on the card
    aa = cv2.GaussianBlur(aa, (0, 0), feather)          # match the original's soft edge

    # shade the ink by the card's own brightness so it sits in the same light
    luma = cv2.cvtColor(np.clip(card, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    luma = cv2.GaussianBlur(luma.astype(np.float32), (0, 0), 9)
    ref = float(np.median(luma[sub_m])) if sub_m.any() else 160.0
    shade = np.clip(luma / max(ref, 1.0), 0.55, 1.22)[..., None]
    ink = cv2.cvtColor(warped[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32) * shade

    out = card * (1 - aa[..., None]) + ink * aa[..., None]
    # feather the blanked band's own edge so it does not read as a rectangle
    be = cv2.GaussianBlur(sub_m.astype(np.float32), (0, 0), 2.0)
    be = np.clip((be - 0.15) * 2.2, 0, 1)[..., None]
    frame[y0:y1, x0:x1] = np.clip(out * be + src * (1 - be), 0, 255).astype(np.uint8)
    return int(sub_m.sum())
