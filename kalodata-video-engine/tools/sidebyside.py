"""Original above, render below, at the frames and positions that were painted.

Two questions, one picture. Is the mark gone -- and does what replaced it look like
fabric? The second is the one a score cannot answer and the one the owner checks by
watching: a patch that is visible is its own failure, and every visible patch in this
project was found by looking, never by a number.

    python sidebyside.py <vid> <accept.json> <groups.json> <sweep_dir> <out.png> [n]
"""
import cv2, json, numpy as np, sys

vid, ACC, GRP, SW, out = sys.argv[1:6]
N = int(sys.argv[6]) if len(sys.argv) > 6 else 6
R = 70; T = 200

acc = json.load(open(ACC))[vid]
grp = json.load(open(GRP))[vid]
tr = json.load(open('%s/%s.json' % (SW, vid)))['tracks']

pts = []
for gi in acc:
    for c in grp[gi]:
        for p in tr[int(c)]['pts']:
            pts.append((p['f'], p['x'], p['y'], p['ncc']))
pts.sort(key=lambda t: -t[3])          # the frames where it scored HIGHEST
pick, seen = [], []
for f, x, y, s in pts:
    if any(abs(f - g) < 25 for g in seen):
        continue
    pick.append((f, x, y, s)); seen.append(f)
    if len(pick) >= N:
        break
pick.sort()

def grab(path, wanted):
    """Sequential decode. cv2.set(POS_FRAMES) lies on H.264 and that lie is why a mark
    measured at one frame was erased at another."""
    cap = cv2.VideoCapture(path); want = set(wanted); got = {}; i = 0
    while want:
        ok, img = cap.read()
        if not ok:
            break
        if i in want:
            got[i] = img; want.discard(i)
        i += 1
    cap.release(); return got

fs = [p[0] for p in pick]
A = grab('../videos/%s.mp4' % vid, fs)
B = grab('clean/%s.mp4' % vid, fs)

def tile(img, x, y):
    if img is None:
        return np.zeros((T, T, 3), np.uint8)
    H, W = img.shape[:2]
    x0, y0 = max(0, x - R), max(0, y - R)
    c = img[y0:min(H, y + R), x0:min(W, x + R)]
    if c.size == 0:
        return np.zeros((T, T, 3), np.uint8)
    return cv2.resize(c, (T, T), interpolation=cv2.INTER_NEAREST)

cols = []
for f, x, y, s in pick:
    a, b = tile(A.get(f), x, y), tile(B.get(f), x, y)
    col = np.zeros((2 * T + 44, T, 3), np.uint8)
    col[22:22 + T] = a; col[44 + T:] = b
    cv2.putText(col, 'f%d %.2f' % (f, s), (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (120, 255, 120), 1)
    cv2.putText(col, 'render', (3, 39 + T), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (120, 200, 255), 1)
    cols.append(col)
cv2.imwrite(out, np.hstack(cols) if cols else np.zeros((10, 10, 3), np.uint8))
print(out, len(cols))
