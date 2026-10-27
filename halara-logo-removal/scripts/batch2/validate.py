"""Keep only the tracked frames where the mark is actually present.

A seeded tracker follows its template wherever the best match is, so once the
mark leaves the shot it locks onto whatever is static - on #02 it settled on
some railings and reported a match quality of 1.00 for two hundred frames.
Match quality says "this looks like what I was following", not "the mark is
here", so it cannot be the gate.

The gate is the mark's own physical signature, the same one mark2 uses: a
compact bright, low-saturation blob that stands clear of the surface around it
and has internal structure. Applied at the tracked position, it drops the
false-locked stretches and keeps the real ones.

Usage: validate.py VIDEO TRACK.json OUT.json
"""
import sys, json, subprocess
import numpy as np, cv2

vid, tj, outp = sys.argv[1], sys.argv[2], sys.argv[3]
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
W, H = int(s["width"]), int(s["height"])
trk = json.load(open(tj))
want = {int(k): v for k, v in trk.items()}

pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; i = 0; keep = {}; stats = []
mx = max(want)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in want:
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        out = []
        for d in want[i]:
            x, y = int(d["x"]), int(d["y"])
            r = int(d.get("r", 10))
            x0, y0 = max(0, x-r), max(0, y-r)
            x1, y1 = min(W, x+r), min(H, y+r)
            core = hsv[y0:y1, x0:x1]
            if core.size == 0:
                continue
            # a wider ring for the surface the mark sits on
            p = r + r
            rx0, ry0 = max(0, x-p), max(0, y-p)
            rx1, ry1 = min(W, x+p), min(H, y+p)
            ring = hsv[ry0:ry1, rx0:rx1]
            m = np.ones(ring.shape[:2], bool)
            m[y0-ry0:y1-ry0, x0-rx0:x1-rx0] = False
            if m.sum() < 60:
                continue
            V = core[:, :, 2].astype(np.float32); S = core[:, :, 1].astype(np.float32)
            bright = (V > 140) & (S < 90)
            if bright.sum() < 18:
                continue
            lift = float(V[bright].mean() - ring[:, :, 2][m].mean())
            if lift < 26:
                continue
            # internal structure: the glyph is darker than the disc around it
            bv = V[bright]
            if float(bv.max() - bv.min()) < 26:
                continue
            d2 = dict(d); d2["lift"] = round(lift, 1)
            out.append(d2)
            stats.append((i, lift))
        if out:
            keep[str(i)] = out
    i += 1
pr.stdout.close(); pr.wait()

ks = sorted(int(k) for k in keep)
json.dump(keep, open(outp, "w"))
print(f"{len(want)} tracked -> {len(keep)} validated")
if ks:
    runs = []
    a = ks[0]; prev = ks[0]
    for k in ks[1:]:
        if k - prev > 4:
            runs.append((a, prev)); a = k
        prev = k
    runs.append((a, prev))
    print("kept spans:", runs)
