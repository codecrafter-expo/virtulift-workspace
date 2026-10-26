"""Per-frame OCR of one video, both orientations, for the typed wordmark.

The first pass sampled every tenth frame, which is fine for deciding whether a
video carries the wordmark at all and useless for masking it: the packaging is
hand-held and moves far enough in ten frames that an interpolated box misses it.
This reads every frame so the mask can follow the thing.

The packaging is held up to the phone, so it reads mirrored more often than not;
both orientations are scanned and the mirrored box is mapped back to real
coordinates.
"""
import os, sys, json, subprocess, time
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
ocr = RapidOCR()
NEED = ("halara", "halar", "alara", "hilara", "ereleh", "aralah")


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


vid = sys.argv[1]
src = os.path.join(HERE, "videos", vid + ".mp4")
out = sys.argv[2]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 1
w, h, N = probe(src)
pr = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=w*h*3*8)
n = w*h*3; i = 0; hits = {}; t0 = time.time()
while True:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i % STEP == 0:
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        found = []
        for orient in ("nor", "mir"):
            img = f if orient == "nor" else f[:, ::-1]
            r, _ = ocr(img)
            for box, txt, conf in (r or []):
                t = "".join(ch for ch in txt.lower() if ch.isalnum())
                if not any(k in t for k in NEED):
                    continue
                xs = [p[0] for p in box]; ys = [p[1] for p in box]
                x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
                if orient == "mir":
                    x0, x1 = w - x1, w - x0
                found.append({"box": [int(x0), int(y0), int(x1), int(y1)],
                              "text": txt, "conf": round(float(conf), 3), "orient": orient})
        if found:
            hits[str(i)] = found
    i += 1
pr.stdout.close(); pr.wait()
json.dump({"w": w, "h": h, "frames": N, "step": STEP, "hits": hits}, open(out, "w"))
print(f"{vid}: scanned {i} frames step={STEP}, wordmark on {len(hits)} "
      f"({time.time()-t0:.0f}s)")
if hits:
    ks = sorted(int(k) for k in hits)
    print("  first/last:", ks[0], ks[-1])
    gaps = [(a, b) for a, b in zip(ks, ks[1:]) if b - a > 5*STEP]
    print("  gaps >5 steps:", gaps[:12])
