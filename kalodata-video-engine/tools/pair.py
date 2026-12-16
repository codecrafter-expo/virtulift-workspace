"""Original above, render below, every frame in a range. The check that has caught
every failure the sampled panels missed: consecutive frames, both files, same crop."""
import cv2, numpy as np, sys
from srcvid import video_path
v, cx, cy, R, f0, f1 = sys.argv[1], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
out = sys.argv[2]
src = sys.argv[8] if len(sys.argv) > 8 else 'bt'
def grab(p):
    cap = cv2.VideoCapture(p); d = {}; i = 0
    while True:
        ok, img = cap.read()
        if not ok or i > f1: break
        if f0 <= i <= f1:
            H, W = img.shape[:2]
            t = cv2.resize(img[max(0,cy-R):min(H,cy+R), max(0,cx-R):min(W,cx+R)], (160, 160))
            cv2.putText(t, 'f%d' % i, (3, 15), 0, 0.45, (0, 255, 0), 1)
            d[i] = t
        i += 1
    cap.release(); return d
A = grab(video_path(v)); B = grab('%s/%s.mp4' % (src, v))
ks = [k for k in range(f0, f1 + 1) if k in A and k in B]
cv2.imwrite(out, np.vstack([np.hstack([A[k] for k in ks]), np.hstack([B[k] for k in ks])]))
print(out, len(ks))
