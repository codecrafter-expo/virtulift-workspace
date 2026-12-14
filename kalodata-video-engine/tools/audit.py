"""Score every spot the painter touched, in the RENDER, so review can start where the
edit is most likely to show.

Two things can be wrong at a painted spot, and they are opposites, so both are measured:
the mark can have SURVIVED (a bright compact thing is still sitting there), or the patch
can SHOW (it sits at a different level from the fabric around it, or is flatter than it).
A patch that reads as an edit is its own failure, so neither is treated as secondary.

This orders attention. It decides nothing: every spot it ranks is still looked at.
"""
import cv2, json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

R_IN, R_OUT = 9, 18


def score_frame(img, pts):
    out = []
    H, W = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for (x, y) in pts:
        x0, y0 = max(0, x - R_OUT), max(0, y - R_OUT)
        x1, y1 = min(W, x + R_OUT), min(H, y + R_OUT)
        if x1 - x0 < 2 * R_IN or y1 - y0 < 2 * R_IN:
            continue
        w = g[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1]
        rad = np.sqrt((xx - x) ** 2.0 + (yy - y) ** 2.0)
        inn, ring = rad <= R_IN, (rad > R_IN + 2) & (rad <= R_OUT)
        if inn.sum() < 8 or ring.sum() < 20:
            continue
        rv, iv = w[ring], w[inn]
        rmed, rstd = float(np.median(rv)), float(rv.std())
        lev = abs(float(np.median(iv)) - rmed) / max(rstd, 3.0)
        tex = max(0.0, rstd - float(iv.std())) / max(rstd, 3.0)
        # survivor: the brightest small bright thing still inside the patch
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
        th = cv2.GaussianBlur(cv2.morphologyEx(w.astype(np.uint8), cv2.MORPH_TOPHAT, k), (0, 0), 1.0)
        surv = float(th[inn].max())
        out.append((x, y, round(lev, 2), round(tex, 2), round(surv, 1)))
    return out


def main():
    vid, src = sys.argv[1], sys.argv[2]
    spots = {int(k): [tuple(p) for p in v] for k, v in json.load(open('spots/%s.json' % vid)).items()}
    cap = cv2.VideoCapture('%s/%s.mp4' % (src, vid))
    rows, i = [], 0
    while spots:
        ok, img = cap.read()
        if not ok:
            break
        pts = spots.pop(i, None)
        if pts:
            for r in score_frame(img, pts):
                rows.append((i,) + r)
        i += 1
    cap.release()
    json.dump(rows, open('audit_%s.json' % vid, 'w'))
    if rows:
        show = sorted(rows, key=lambda r: -(max(r[3], r[4]) + r[5] / 25.0))[:5]
        print(vid, 'spots', len(rows), 'worst', show[0][0], 'lev %.2f tex %.2f surv %.1f' % show[0][3:6])
    else:
        print(vid, 'spots 0')


main()
