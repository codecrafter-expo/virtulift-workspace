"""Sweep a whole video for one known mark, taken from a confirmed sighting.

Used after a mark is found by eye in one frame, to answer "where else?" without
assuming the general detector would have caught it - on #14 the general detector
returned 1465 spots and not one of them was the glyph that is plainly on the hip.

Usage: globalscan.py VIDEO SEEDFRAME X Y HALF OUT.json [thr]
"""
import sys, json, subprocess
import numpy as np, cv2

vid = sys.argv[1]
SF, SX, SY, HALF = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
outp = sys.argv[6]
THR = float(sys.argv[7]) if len(sys.argv) > 7 else 0.62

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height,nb_frames","-of","json",vid],capture_output=True,text=True).stdout)["streams"][0]
W, H = int(s["width"]), int(s["height"]); N = int(s.get("nb_frames") or 0)

pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; i = 0; tpl = None; hits = {}
# two passes would need the file twice; instead grab the template on the way past
frames = []
while True:
    b = pr.stdout.read(n)
    if len(b) < n: break
    g = cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(H,W,3), cv2.COLOR_BGR2GRAY)
    frames.append(g)
    i += 1
pr.stdout.close(); pr.wait()
tpl = frames[SF][SY-HALF:SY+HALF, SX-HALF:SX+HALF]
# several scales, because the mark changes size as the camera moves
scales = [0.7, 0.85, 1.0, 1.2, 1.45]
for f, g in enumerate(frames):
    best = (0.0, None, 1.0)
    for sc in scales:
        t = cv2.resize(tpl, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        if t.shape[0] >= H or t.shape[1] >= W: continue
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]:
            best = (mv, (ml[0]+t.shape[1]//2, ml[1]+t.shape[0]//2), sc)
    if best[0] >= THR:
        hits[str(f)] = [{"x": int(best[1][0]), "y": int(best[1][1]),
                         "r": float(HALF*best[2]), "a": 1, "score": round(best[0],3)}]
json.dump(hits, open(outp,"w"))
ks = sorted(int(k) for k in hits)
print(f"frames={len(frames)} thr={THR} hits={len(ks)}")
if ks:
    runs=[]; a=ks[0]; prev=ks[0]
    for k in ks[1:]:
        if k-prev>8: runs.append((a,prev)); a=k
        prev=k
    runs.append((a,prev))
    print("spans:", runs)
