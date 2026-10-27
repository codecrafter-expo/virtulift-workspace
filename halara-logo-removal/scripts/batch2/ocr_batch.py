"""Sweep a batch for the on-screen wordmark, both orientations.

Mirrored reads matter: creators hold packaging up to a phone camera, so the tag
reads backwards far more often than forwards - in the first batch EVERY one of
209 wordmark frames was mirrored. Scanning only the normal orientation would
have reported that video clean.

Every Nth frame here, which is enough to decide whether a video carries the
wordmark at all and where. Masking needs per-frame boxes; that is a second,
targeted pass over only the videos this one flags.

Usage: ocr_batch.py BATCH.json OUT.json [step]
"""
import os, sys, json, subprocess, time
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos")
ocr = RapidOCR()
NEED = ("halara", "halar", "alara", "hilara", "ereleh", "aralah")


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


batch = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 10
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}

for r in batch:
    vid = str(r["vid"])
    if vid in res:
        continue
    p = os.path.join(VID, vid + ".mp4")
    if not os.path.exists(p):
        continue
    w, h, N = probe(p)
    t0 = time.time()
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    hits = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n:
            break
        if i % STEP == 0:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            found = []
            for orient in ("nor", "mir"):
                img = f if orient == "nor" else f[:, ::-1]
                got, _ = ocr(img)
                for box, txt, conf in (got or []):
                    t = "".join(c for c in txt.lower() if c.isalnum())
                    if not any(k in t for k in NEED):
                        continue
                    xs = [q[0] for q in box]; ys = [q[1] for q in box]
                    x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
                    if orient == "mir":
                        x0, x1 = w - x1, w - x0
                    found.append({"box": [int(x0), int(y0), int(x1), int(y1)],
                                  "text": txt, "conf": round(float(conf), 3),
                                  "orient": orient})
            if found:
                hits[str(i)] = found
        i += 1
    pr.stdout.close(); pr.wait()
    res[vid] = {"rank": r["rank"], "w": w, "h": h, "frames": i, "step": STEP,
                "hits": hits, "secs": round(time.time() - t0, 1)}
    json.dump(res, open(OUT, "w"), indent=0)
    ks = sorted(int(k) for k in hits)
    span = "%d-%d" % (ks[0], ks[-1]) if ks else "-"
    print("  #%-3s %s  sampled=%d  wordmark on %d (%s)  (%.0fs)"
          % (r["rank"], vid, i // STEP, len(hits), span, time.time() - t0), flush=True)

flagged = [(v["rank"], k) for k, v in res.items() if v["hits"]]
print("\nDONE. %d of %d carry an on-screen wordmark: ranks %s"
      % (len(flagged), len(res), sorted(x[0] for x in flagged)))
