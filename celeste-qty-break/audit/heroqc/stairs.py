"""Garment mask + cascade 'staircase' detection (count leggings from the stepped waistband tops)."""
import numpy as np, cv2


def bg_ref_lab(lab, frame=16):
    fr = np.concatenate([lab[:frame].reshape(-1, 3), lab[-frame:].reshape(-1, 3), lab[:, :frame].reshape(-1, 3), lab[:, -frame:].reshape(-1, 3)])
    return np.median(fr, 0)


def garment_mask(lab, ref, T=5.0, min_area=800):
    """Pixels more than T (dE76) from the edge background colour, opened, small blobs dropped, holes filled."""
    d = np.sqrt(((lab - ref) ** 2).sum(-1))
    m = (d > T).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.isin(lbl, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > min_area]).astype(np.uint8)
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(keep)
    cv2.drawContours(filled, cnts, -1, 1, thickness=cv2.FILLED)
    return filled, d


def profiles(m):
    h, w = m.shape
    has = m.any(0)
    top = np.where(has, m.argmax(0), -1)
    bot = np.where(has, h - 1 - m[::-1].argmax(0), -1)
    return top, bot


def _runmed(top, k=5):
    t = np.where(top >= 0, top.astype(float), np.nan)
    p = np.pad(t, (k // 2, k // 2), constant_values=np.nan)
    win = np.lib.stride_tricks.sliding_window_view(p, k)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            med = np.nanmedian(win, axis=1)
    return np.where(top >= 0, med, np.nan)


def plateaus(top, min_len=22, step_tol=3, span_tol=14):
    """Flat runs of the mask's top edge = waistband tops; one per legging in a back-left -> front-right cascade."""
    xs = np.nonzero(top >= 0)[0]
    if len(xs) == 0:
        return []
    tm = _runmed(top)
    segs = []
    start = xs[0]; lo = hi = tm[xs[0]]; prev = xs[0]
    for x in xs[1:]:
        jump = abs(tm[x] - tm[prev]) > step_tol or x != prev + 1
        nlo, nhi = min(lo, tm[x]), max(hi, tm[x])
        if jump or (nhi - nlo) > span_tol:
            segs.append((start, prev)); start = x; lo = hi = tm[x]
        else:
            lo, hi = nlo, nhi
        prev = x
    segs.append((start, prev))
    segs = [(int(a), int(b), float(np.median(tm[a:b + 1]))) for a, b in segs if b - a + 1 >= min_len]
    out = []
    for s in segs:
        if out and abs(out[-1][2] - s[2]) < 10 and s[0] - out[-1][1] < 14:
            a, b, y = out[-1]; out[-1] = (a, s[1], (y + s[2]) / 2)
        else:
            out.append(s)
    return out
