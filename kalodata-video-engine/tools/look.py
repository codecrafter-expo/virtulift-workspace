"""A strip of consecutive frames from any file, original or render, at one spot."""
import cv2, numpy as np, sys
src, vid, f0, x, y, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
n = int(sys.argv[7]) if len(sys.argv) > 7 else 6
step = int(sys.argv[8]) if len(sys.argv) > 8 else 2
R = int(sys.argv[9]) if len(sys.argv) > 9 else 60
T = 220
want = [f0 + i * step for i in range(n)]
cap = cv2.VideoCapture('%s/%s.mp4' % (src, vid)); got = {}; i = 0; mx = max(want)
while i <= mx:
    ok, img = cap.read()
    if not ok: break
    if i in want: got[i] = img
    i += 1
cap.release()
cols = []
for f in want:
    img = got.get(f)
    t = np.zeros((T, T, 3), np.uint8)
    if img is not None:
        H, W = img.shape[:2]
        c = img[max(0, y-R):min(H, y+R), max(0, x-R):min(W, x+R)]
        if c.size: t = cv2.resize(c, (T, T), interpolation=cv2.INTER_NEAREST)
    col = np.zeros((T + 22, T, 3), np.uint8); col[22:] = t
    cv2.putText(col, 'f%d' % f, (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (120, 255, 120), 1)
    cols.append(col)
cv2.imwrite(out, np.hstack(cols)); print(out)
