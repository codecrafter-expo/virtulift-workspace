"""A strip of real frames around one position, big enough to judge.

The context panel answers "where is this"; when the answer is "on the garment" the next
question is "what is it", and a single blurry zoom cannot settle that. A few consecutive
frames can: a tag or a print holds its shape while the cloth moves, a fold does not.
"""
import os, sys
import cv2, numpy as np
vid, f0, x, y = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
out = sys.argv[5]
n = int(sys.argv[6]) if len(sys.argv) > 6 else 6
step = int(sys.argv[7]) if len(sys.argv) > 7 else 3
R = int(sys.argv[8]) if len(sys.argv) > 8 else 70
want = [f0 + i * step for i in range(n)]
cap = cv2.VideoCapture('../videos/%s.mp4' % vid)
got, fi = {}, 0
while True:
    ok, img = cap.read()
    if not ok:
        break
    if fi in want:
        h, w = img.shape[:2]
        x0, y0 = max(0, x - R), max(0, y - R)
        c = img[y0:min(h, y + R), x0:min(w, x + R)]
        got[fi] = cv2.resize(c, (260, 260), interpolation=cv2.INTER_CUBIC)
    fi += 1
    if fi > max(want):
        break
cap.release()
tiles = [got[f] for f in want if f in got]
if not tiles:
    print('no frames'); sys.exit(1)
sh = np.full((300, len(tiles) * 266 + 6, 3), 32, np.uint8)
for k, (f, t) in enumerate(zip([f for f in want if f in got], tiles)):
    sh[34:294, 3 + k * 266:3 + k * 266 + 260] = t
    cv2.putText(sh, 'f%d' % f, (6 + k * 266, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (120, 255, 160), 1, cv2.LINE_AA)
cv2.imwrite(out, sh)
print(out, len(tiles))
