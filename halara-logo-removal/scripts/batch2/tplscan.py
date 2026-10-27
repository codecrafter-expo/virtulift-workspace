"""Scan a clip for a mark using a patch cut from a confirmed sighting.

For a faint printed glyph on mid-grey fabric the blob detectors have nothing to
hold on to - at f216 of #14 only 42 pixels clear a bright-and-unsaturated gate,
so no amount of relaxing finds it without also finding the ceiling lights. The
mark's SHAPE is still distinctive, so match on that instead, over several
scales, and report the score distribution rather than guessing a threshold.

Usage: tplscan.py VIDEO SEEDFRAME X Y HALF OUT.json [thr]
"""
import sys, json, subprocess
import numpy as np, cv2

vid = sys.argv[1]
SF, SX, SY, HALF = (int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
outp = sys.argv[6]
THR = float(sys.argv[7]) if len(sys.argv) > 7 else None

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
W, H = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; frames = []
while True:
    b = pr.stdout.read(n)
    if len(b) < n: break
    g = cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(H,W,3), cv2.COLOR_BGR2GRAY)
    frames.append(cv2.GaussianBlur(g, (0,0), 0.8))
pr.stdout.close(); pr.wait()

tpl0 = frames[SF][SY-HALF:SY+HALF, SX-HALF:SX+HALF].astype(np.float32)
tpl0 -= tpl0.mean()
best = []
for f, g in enumerate(frames):
    gm = g.astype(np.float32)
    top = (0.0, None, 1.0)
    for sc in (0.75, 0.9, 1.0, 1.15, 1.35):
        t = cv2.resize(tpl0, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        if t.shape[0] >= H or t.shape[1] >= W: continue
        r = cv2.matchTemplate(gm, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > top[0]:
            top = (mv, (ml[0]+t.shape[1]//2, ml[1]+t.shape[0]//2), sc)
    best.append(top)

sc = np.array([b[0] for b in best])
print("frames", len(frames))
for q in (50, 75, 90, 95, 98, 99, 100):
    print("  p%-3d %.3f" % (q, np.percentile(sc, q)))
if THR is None:
    THR = float(np.percentile(sc, 90))
    print("defaulting threshold to p90 = %.3f" % THR)
hits = {}
for f, (v, pos, s2) in enumerate(best):
    if v >= THR and pos:
        hits[str(f)] = [{"x": int(pos[0]), "y": int(pos[1]), "r": float(HALF*s2),
                         "a": 1, "score": round(v, 3)}]
json.dump(hits, open(outp, "w"))
ks = sorted(int(k) for k in hits)
print("thr %.3f -> %d frames" % (THR, len(ks)))
if ks:
    runs=[]; a=ks[0]; prev=ks[0]
    for k in ks[1:]:
        if k-prev>8: runs.append((a,prev)); a=k
        prev=k
    runs.append((a,prev))
    print("spans:", [r for r in runs if r[1]-r[0] >= 3])
