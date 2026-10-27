"""Find pale discs on fabric by SHAPE alone, with no appearance gate.

The template-gated detector missed one roundel of a pair outright - it was
never reported at any threshold - so re-running that same detector over the
output cannot find that class of miss. This looks for the physical thing
instead: a compact, roughly round, pale region sitting on a darker surface,
with no opinion about what is printed inside it.

Usage: disc.py VIDEO OUT.json
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def discs(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    V, S = hsv[:, :, 2], hsv[:, :, 1]
    pale = ((V > 165) & (S < 70)).astype(np.uint8)
    if pale.sum() < 200:
        return []
    pale = cv2.morphologyEx(pale, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(pale, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < 400 or a > 14000: continue
        if bw < 18 or bh < 18: continue
        ar = bw / float(bh)
        if not 0.62 <= ar <= 1.62: continue          # a disc, not a streak
        if a / float(bw * bh) < 0.58: continue       # filled, not a ring of noise
        cx, cy = int(x + bw / 2), int(y + bh / 2)
        r = max(bw, bh)
        p = int(r * 0.8)
        rx0, ry0 = max(0, cx - p - r // 2), max(0, cy - p - r // 2)
        rx1, ry1 = min(w, cx + p + r // 2), min(h, cy + p + r // 2)
        ring = V[ry0:ry1, rx0:rx1].astype(np.float32)
        inner = np.zeros(ring.shape, bool)
        inner[max(0, y - ry0):y - ry0 + bh, max(0, x - rx0):x - rx0 + bw] = True
        sur = ring[~inner]
        if sur.size < 150: continue
        if ring[inner].mean() - sur.mean() < 34: continue
        if sur.std() > 46: continue                  # sitting on cloth, not on clutter
        out.append({"x": cx, "y": cy, "bw": int(bw), "bh": int(bh),
                    "r": float(r / 2.0), "a": 1,
                    "lift": round(float(ring[inner].mean() - sur.mean()), 1),
                    "score": round(float(a) / (bw * bh), 3)})
    return out


def worker(arg):
    path, lo, hi = arg
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi: break
        if i >= lo:
            d = discs(np.frombuffer(b, np.uint8).reshape(h, w, 3))
            if d: res[str(i)] = d
        i += 1
    pr.stdout.close(); pr.wait()
    return res


if __name__ == "__main__":
    mp.freeze_support()
    vid, outp = sys.argv[1], sys.argv[2]
    w, h, N = probe(vid)
    J = 8; step = (N+J-1)//J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k+step)) for k in range(0, N, step)])
    res = {}
    for p in parts: res.update(p)
    json.dump(res, open(outp, "w"))
    print("frames=%d det_frames=%d spots=%d" % (N, len(res), sum(len(v) for v in res.values())))
