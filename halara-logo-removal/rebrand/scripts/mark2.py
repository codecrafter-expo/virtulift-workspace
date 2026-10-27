"""Find EVERY brand mark in a frame, then keep the ones that look like the mark.

Two lessons are built in.

The roundel detectors returned their single best match per frame and reported
"427 detections in 427 frames", which reads as complete and is not: the subject
wears leggings, both legs are in shot, and most frames carry TWO marks. Measure
presence and you will ship the second one. So: enumerate all candidates.

Enumerating alone over-fires on nails, teeth, eyebrows and blown highlights, so
each candidate is then scored against the canonical glyph in both polarities -
white disc with the glyph punched out, and the glyph printed straight on the
fabric. Extent finds them; appearance keeps them. Neither signal works alone.

Usage: mark2.py VIDEO OUT.json [--thr 0.42]
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, "panel", "template.npy")).astype(np.float32)
TMSK = np.load(os.path.join(HERE, "panel", "template_mask.npy")).astype(bool)
TS = TPL.shape[0]
_t = TPL[TMSK]
TPLn = (TPL - _t.mean()) / (_t.std() + 1e-6)

MIN_A, MAX_A = 120, 9000


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def score(gray, cx, cy, half):
    """Correlation with the canonical glyph, best of both polarities."""
    h, w = gray.shape
    x0, y0 = max(0, cx-half), max(0, cy-half)
    x1, y1 = min(w, cx+half), min(h, cy+half)
    if x1-x0 < 10 or y1-y0 < 10:
        return 0.0
    c = cv2.resize(gray[y0:y1, x0:x1], (TS, TS), interpolation=cv2.INTER_AREA).astype(np.float32)
    v = c[TMSK]
    sd = v.std()
    if sd < 4:
        return 0.0
    cn = (c - v.mean()) / sd
    a = float((cn[TMSK] * TPLn[TMSK]).mean())
    return max(a, -a)          # the printed glyph is the disc's negative


def candidates(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    V, S = hsv[:,:,2], hsv[:,:,1]
    white = ((V > 150) & (S < 72)).astype(np.uint8)
    if white.sum() < MIN_A:
        return []
    loc = cv2.blur(V.astype(np.float32), (61, 61))
    white &= (V.astype(np.float32) > loc + 38).astype(np.uint8)
    glued = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((9,9),np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(glued, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < MIN_A or a > MAX_A: continue
        if bw < 12 or bh < 10 or bw > w*0.5 or bh > h*0.33: continue
        ar = bw/float(bh)
        if ar < 0.5 or ar > 4.0: continue
        cx, cy = int(x+bw/2), int(y+bh/2)
        half = int(max(bw, bh) * 0.62) + 4
        sc = score(gray, cx, cy, half)
        out.append({"x": cx, "y": cy, "bw": int(bw), "bh": int(bh),
                    "r": float(max(bw, bh)/2.0), "score": round(sc, 4), "a": 1})
    return out


def worker(arg):
    path, lo, hi, thr = arg
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi: break
        if i >= lo:
            keep = [d for d in candidates(np.frombuffer(b,np.uint8).reshape(h,w,3))
                    if d["score"] >= thr]
            if keep: res[str(i)] = keep
        i += 1
    pr.stdout.close(); pr.wait()
    return res


if __name__ == "__main__":
    mp.freeze_support()
    vid, outp = sys.argv[1], sys.argv[2]
    thr = float(sys.argv[sys.argv.index("--thr")+1]) if "--thr" in sys.argv else 0.42
    w, h, N = probe(vid)
    J = 8; step = (N+J-1)//J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N,k+step), thr) for k in range(0,N,step)])
    res = {}
    for p in parts: res.update(p)
    json.dump(res, open(outp,"w"))
    per = [len(v) for v in res.values()]
    print(f"frames={N} thr={thr} det_frames={len(res)} spots={sum(per)} "
          f"max_per_frame={max(per) if per else 0} "
          f"two_or_more={sum(1 for p in per if p>=2)}")
