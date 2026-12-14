"""Contact sheet of the spots audit.py ranked worst: original above, render below, the
frame itself and its neighbours, at step 1. One image per video."""
import cv2, json, numpy as np, sys

vid, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
TOP = int(sys.argv[4]) if len(sys.argv) > 4 else 3
rows = json.load(open('audit_%s.json' % vid))
if not rows:
    print('none'); raise SystemExit
rows.sort(key=lambda r: -(max(r[3], r[4]) + r[5] / 25.0))
picks, used = [], []
for r in rows:                              # spread the picks over the video
    if any(abs(r[0] - p[0]) < 12 for p in picks):
        continue
    picks.append(r)
    if len(picks) == TOP:
        break
R, N, T = 55, 7, 150
want = set()
for (f, x, y, *_rest) in picks:
    for k in range(f - N // 2, f + N // 2 + 1):
        want.add(k)


def grab(p):
    cap, d, i = cv2.VideoCapture(p), {}, 0
    hi = max(want)
    while i <= hi:
        ok, img = cap.read()
        if not ok:
            break
        if i in want:
            d[i] = img
        i += 1
    cap.release(); return d


A, B = grab('../videos/%s.mp4' % vid), grab('%s/%s.mp4' % (src, vid))
bands = []
for (f, x, y, lev, tex, surv) in picks:
    ks = [k for k in range(f - N // 2, f + N // 2 + 1) if k in A and k in B]
    def row(D, tag):
        ts = []
        for k in ks:
            img = D[k]; H, W = img.shape[:2]
            t = cv2.resize(img[max(0,y-R):min(H,y+R), max(0,x-R):min(W,x+R)], (T, T))
            cv2.putText(t, 'f%d%s' % (k, '*' if k == f else ''), (3, 14), 0, 0.42, (0,255,0), 1)
            ts.append(t)
        lab = np.zeros((T, 120, 3), np.uint8)
        cv2.putText(lab, tag, (4, 20), 0, 0.42, (255,255,255), 1)
        if tag == 'orig':
            cv2.putText(lab, 'lev %.2f' % lev, (4, 44), 0, 0.38, (200,200,200), 1)
            cv2.putText(lab, 'tex %.2f' % tex, (4, 64), 0, 0.38, (200,200,200), 1)
            cv2.putText(lab, 'surv %.0f' % surv, (4, 84), 0, 0.38, (200,200,200), 1)
        return np.hstack([lab] + ts)
    bands.append(np.vstack([row(A, 'orig'), row(B, 'render')]))
    bands.append(np.full((6, bands[-1].shape[1], 3), 60, np.uint8))
w = max(b.shape[1] for b in bands)
bands = [np.pad(b, ((0,0),(0,w-b.shape[1]),(0,0))) for b in bands]
cv2.imwrite(out, np.vstack(bands))
print(out, [p[0] for p in picks])
