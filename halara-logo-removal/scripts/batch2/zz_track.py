"""For each frame: find the brightest local anomaly in the gusset window and
report its size, contrast over local fabric, and position."""
import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zoomfr
path = os.path.join(HERE, "videos", sys.argv[1] + ".mp4")
lo, hi, step = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
frames = list(range(lo, hi + 1, step))
got, w, h = zoomfr.grab(path, set(frames))
print("%-6s %-9s %-6s %-6s %-6s %s" % ("frame", "pos", "peak", "bg", "d", "blobpx(>bg+8)"))
for fi in sorted(frames):
    if fi not in got: continue
    g = cv2.cvtColor(got[fi], cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = g[370:420, 295:360]                      # gusset window, frame coords
    bg = cv2.medianBlur(win.astype(np.uint8), 9).astype(np.float32)
    d = win - bg
    _, mx, _, loc = cv2.minMaxLoc(d)
    n = int((d > 8).sum())
    px, py = 295 + loc[0], 370 + loc[1]
    print("%-6d %-9s %-6.0f %-6.0f %-6.1f %d" % (fi, "%d,%d" % (px, py),
          win[loc[1], loc[0]], bg[loc[1], loc[0]], mx, n))
