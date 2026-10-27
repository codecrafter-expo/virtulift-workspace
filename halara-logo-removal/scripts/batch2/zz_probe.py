import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zoomfr
path = os.path.join(HERE, "videos", sys.argv[1] + ".mp4")
frames = [int(a) for a in sys.argv[2].split(",")]
cx, cy, R = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
got, w, h = zoomfr.grab(path, set(frames))
print("video %dx%d" % (w, h))
ramp = " .:-=+*#%@"
for fi in sorted(frames):
    if fi not in got: continue
    g = cv2.cvtColor(got[fi], cv2.COLOR_BGR2GRAY).astype(float)
    sub = g[cy-R:cy+R+1, cx-R:cx+R+1]
    lo, hi = sub.min(), sub.max()
    print("\n--- frame %d  x %d-%d y %d-%d  lum %.0f..%.0f" % (fi, cx-R, cx+R, cy-R, cy+R, lo, hi))
    print("      " + "".join("%d" % ((cx-R+j)//10 % 10) for j in range(sub.shape[1])))
    for i in range(sub.shape[0]):
        row = "".join(ramp[min(9, int((v-lo)/max(1e-6,hi-lo)*9.99))] for v in sub[i])
        print("%5d %s" % (cy-R+i, row))
