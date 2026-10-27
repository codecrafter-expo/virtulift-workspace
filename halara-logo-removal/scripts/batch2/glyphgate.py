"""Keep tracked frames whose patch actually correlates with the Halara glyph.

validate.py gated on generic appearance - bright, unsaturated, structured - and
that description also fits white railings, a pale wall and a bare leg, so the
false-locked stretches survived it. The gate has to know what the mark looks
like, not merely that something light is there, so this scores each tracked
position against the canonical glyph in both polarities and keeps the runs that
clear a floor.

Usage: glyphgate.py VIDEO TRACK.json OUT.json [thr] [minrun]
"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark2

vid, tj, outp = sys.argv[1], sys.argv[2], sys.argv[3]
THR = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
MINRUN = int(sys.argv[5]) if len(sys.argv) > 5 else 4

W, H, N = mark2.probe(vid)
trk = {int(k): v for k, v in json.load(open(tj)).items()}
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; i = 0; scored = {}
mx = max(trk)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in trk:
        g = cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(H,W,3), cv2.COLOR_BGR2GRAY)
        best = None
        for d in trk[i]:
            r = int(d.get("r", 10))
            sc = mark2.score(g, int(d["x"]), int(d["y"]), int(r*1.35)+3)
            if best is None or sc > best[0]:
                best = (sc, d)
        scored[i] = (best[0], best[1])
    i += 1
pr.stdout.close(); pr.wait()

ks = sorted(scored)
good = [k for k in ks if scored[k][0] >= THR]
# drop isolated survivors: a real mark persists, a chance correlation does not
runs, cur = [], []
for k in good:
    if cur and k - cur[-1] <= 3:
        cur.append(k)
    else:
        if len(cur) >= MINRUN: runs.append(cur)
        cur = [k]
if len(cur) >= MINRUN: runs.append(cur)

out = {}
for run in runs:
    for k in run:
        d = dict(scored[k][1]); d["gscore"] = round(scored[k][0], 3)
        out[str(k)] = [d]
json.dump(out, open(outp, "w"))
print(f"{len(ks)} tracked, {len(good)} pass thr={THR}, {len(out)} kept in {len(runs)} runs")
for run in runs:
    print(f"  f{run[0]}-{run[-1]}  n={len(run)}  "
          f"gscore {min(scored[k][0] for k in run):.2f}-{max(scored[k][0] for k in run):.2f}")
