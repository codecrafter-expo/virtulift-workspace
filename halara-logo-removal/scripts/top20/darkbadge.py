"""Find the pale badge where it sits on BLACK fabric.

#07 is four and a half minutes of mostly face, kitchen and a blue striped
blanket; the leggings are on screen in short bursts. A general bright-blob
detector returns 8,269 spots over that and buries the badge. Requiring the
surround to be near-black and smooth - which is what a legging close-up looks
like and what a face, a blanket or a kitchen does not - cuts it to the bursts
that actually matter.

Usage: darkbadge.py VIDEO OUT.json
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark2


def find(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    V, S = hsv[:, :, 2], hsv[:, :, 1]
    pale = ((V > 120) & (S < 95)).astype(np.uint8)
    if pale.sum() < 60 or pale.sum() > w*h*0.06:
        return []
    glued = cv2.morphologyEx(pale, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(glued, 8)
    gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < 60 or a > 2600: continue
        if bw < 9 or bh < 8 or bw > 90 or bh > 90: continue
        if not 0.45 <= bw/float(bh) <= 3.2: continue
        cx, cy = int(x+bw/2), int(y+bh/2)
        p = max(bw, bh) * 2
        rx0, ry0 = max(0, cx-p), max(0, cy-p)
        rx1, ry1 = min(w, cx+p), min(h, cy+p)
        ring = V[ry0:ry1, rx0:rx1].astype(np.float32).copy()
        inner = np.zeros(ring.shape, bool)
        inner[max(0,y-ry0):y-ry0+bh, max(0,x-rx0):x-rx0+bw] = True
        sur = ring[~inner]
        if sur.size < 120: continue
        # the badge sits on black fabric: dark, and smooth because it is cloth
        if sur.mean() > 78: continue
        if sur.std() > 34: continue
        if ring[inner].mean() - sur.mean() < 55: continue
        sc = mark2.score(gray, cx, cy, int(max(bw, bh)*0.7)+3)
        out.append({"x": cx, "y": cy, "bw": int(bw), "bh": int(bh),
                    "r": float(max(bw, bh)/2.0), "a": 1,
                    "surround": round(float(sur.mean()), 1), "score": round(sc, 3)})
    return out


def worker(arg):
    path, lo, hi = arg
    w, h, _ = mark2.probe(path)
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi: break
        if i >= lo:
            d = find(np.frombuffer(b, np.uint8).reshape(h, w, 3))
            if d: res[str(i)] = d
        i += 1
    pr.stdout.close(); pr.wait()
    return res


if __name__ == "__main__":
    mp.freeze_support()
    vid, outp = sys.argv[1], sys.argv[2]
    w, h, N = mark2.probe(vid)
    J = 8; step = (N+J-1)//J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k+step)) for k in range(0, N, step)])
    res = {}
    for p in parts: res.update(p)
    json.dump(res, open(outp, "w"))
    ks = sorted(int(k) for k in res)
    print(f"frames={N} det_frames={len(res)} spots={sum(len(v) for v in res.values())}")
    if ks:
        runs = []; a = ks[0]; prev = ks[0]
        for k in ks[1:]:
            if k - prev > 12: runs.append((a, prev)); a = k
            prev = k
        runs.append((a, prev))
        print("bursts:", [(x, y) for x, y in runs if y - x >= 2][:25])
