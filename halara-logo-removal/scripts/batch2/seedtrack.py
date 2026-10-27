"""Follow a mark from one known sighting, forwards and backwards.

A recall-tuned detector still misses a small, low-contrast mark on patterned
fabric - on #02 it caught the roundel in 3 frames of the span it is actually
visible. But one confirmed sighting is enough: take that patch as the template
and search a window around the predicted position in each neighbouring frame,
letting the template drift slowly so it survives rotation and blur. Stop when
the match quality stays below a floor for several frames running, which is what
happens when the mark leaves the shot.

This is the same idea as track9.py's relocation step, seeded by hand instead of
by a tracklet, for the cases where the detector cannot find the thing twice.

Usage: seedtrack.py VIDEO OUT.json FRAME X Y SIZE [f0] [f1]
"""
import sys, os, json, subprocess
import numpy as np, cv2

vid, outp = sys.argv[1], sys.argv[2]
SF, SX, SY, SZ = (int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height,nb_frames","-of","json",vid],capture_output=True,text=True).stdout)["streams"][0]
W, H = int(s["width"]), int(s["height"]); N = int(s.get("nb_frames") or 0)
F0 = int(sys.argv[7]) if len(sys.argv) > 7 else max(0, SF - 260)
F1 = int(sys.argv[8]) if len(sys.argv) > 8 else min(N, SF + 260)

pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; i = 0; buf = {}
while i < F1:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i >= F0:
        buf[i] = cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(H,W,3), cv2.COLOR_BGR2GRAY)
    i += 1
pr.stdout.close(); pr.wait()
print(f"buffered {len(buf)} frames [{F0},{F1})")

R = SZ // 2 + 3
SEARCH = 30
FLOOR = 0.52
PATIENCE = 6


def patch(g, x, y, r):
    x0, y0 = max(0, x-r), max(0, y-r)
    return g[y0:y0+2*r, x0:x0+2*r]


def step(tpl, g, px, py):
    x0, y0 = max(0, px-R-SEARCH), max(0, py-R-SEARCH)
    x1, y1 = min(W, px+R+SEARCH), min(H, py+R+SEARCH)
    win = g[y0:y1, x0:x1]
    if win.shape[0] <= tpl.shape[0] or win.shape[1] <= tpl.shape[1]:
        return None, 0.0
    res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
    _, mv, _, ml = cv2.minMaxLoc(res)
    return (x0 + ml[0] + tpl.shape[1]//2, y0 + ml[1] + tpl.shape[0]//2), float(mv)


seed = patch(buf[SF], SX, SY, R)
out = {str(SF): [{"x": SX, "y": SY, "r": float(R), "a": 1, "score": 1.0}]}
for direction in (1, -1):
    tpl = seed.copy(); px, py = SX, SY; miss = 0
    f = SF + direction
    while F0 <= f < F1:
        g = buf.get(f)
        if g is None:
            break
        pos, q = step(tpl, g, px, py)
        if pos is None or q < FLOOR:
            miss += 1
            if miss >= PATIENCE:
                break
            f += direction
            continue
        miss = 0
        px, py = pos
        out[str(f)] = [{"x": int(px), "y": int(py), "r": float(R), "a": 1, "score": round(q,3)}]
        # let the template drift so rotation and blur do not break the lock
        new = patch(g, px, py, R)
        if new.shape == tpl.shape:
            tpl = cv2.addWeighted(tpl, 0.75, new, 0.25, 0)
        f += direction

ks = sorted(int(k) for k in out)
json.dump(out, open(outp, "w"))
print(f"tracked {len(out)} frames: {ks[0]}..{ks[-1]}")
qs = [out[str(k)][0]["score"] for k in ks]
print(f"match quality min {min(qs):.2f} mean {sum(qs)/len(qs):.2f}")
