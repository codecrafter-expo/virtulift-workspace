"""Find small THIN-STROKE bright glyphs on fabric. The fourth key.

The other three detectors all miss the garment glyph outright. Measured against
the one confirmed example in the first batch - rank 14, the white mark on the
navy legging at frames 205-235 - the glyph template passes return nothing at
either threshold and the disc detector returns nothing, across all 31 frames.
The disc one cannot possibly fire: it requires a component to fill 58% of its
own bounding box, and a letterform is mostly background inside its box. The
template ones want more pixels than a 20px mark has.

So this keys on stroke morphology instead of on a template or on fill. A white
top-hat removes anything broader than the kernel, which deletes lit skin, sunlit
wall and the soft shading of cloth and leaves thin bright strokes standing; what
survives at roughly logo size, with LOW fill, sitting on a locally uniform and
darker surface, is a candidate. Low fill is the exact complement of the disc
detector's gate, which is the point - a key that excludes what the others
require cannot share their blind spot.

It is deliberately loose. It returns a few hundred spots per clip, most of them
fabric seams and jewellery glints, and that is the correct trade: these go to a
contact sheet to be looked at, and a miss there is unrecoverable while a false
positive costs one glance.

Usage: stroke.py VIDEO OUT.json
"""
import sys, json, subprocess
import numpy as np, cv2
import multiprocessing as mp

TOPHAT = 15        # wider than a stroke, narrower than the glyph
THR = 26           # top-hat response that counts as a stroke
JOIN = 3           # dilate to pull the strokes of one letterform together


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TOPHAT, TOPHAT))
_J = np.ones((JOIN, JOIN), np.uint8)


def strokes(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    V, S = hsv[:, :, 2].astype(np.float32), hsv[:, :, 1].astype(np.float32)
    wn = (V * (255.0 - S) / 255.0).astype(np.uint8)      # white, not merely bright
    th = cv2.morphologyEx(wn, cv2.MORPH_TOPHAT, _K)
    m = (th >= THR).astype(np.uint8)
    if m.sum() < 12:
        return []
    m = cv2.dilate(m, _J)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if not (20 <= a <= 1400):
            continue
        if not (8 <= bw <= 72 and 8 <= bh <= 72):
            continue
        ar = bw / float(bh)
        if not 0.33 <= ar <= 3.0:
            continue
        fill = a / float(bw * bh)
        if not 0.10 <= fill <= 0.72:        # a letterform, not a blob
            continue
        cx, cy = int(x + bw / 2), int(y + bh / 2)
        r = max(bw, bh)
        p = int(r * 0.9) + 6
        rx0, ry0 = max(0, x - p), max(0, y - p)
        rx1, ry1 = min(w, x + bw + p), min(h, y + bh + p)
        win = wn[ry0:ry1, rx0:rx1].astype(np.float32)
        if win.size < 120:
            continue
        inner = np.zeros(win.shape, bool)
        inner[y - ry0:y - ry0 + bh, x - rx0:x - rx0 + bw] = True
        comp = (lab[ry0:ry1, rx0:rx1] == i)
        sur = win[~inner]
        if sur.size < 80:
            continue
        lift = float(win[comp].mean() - sur.mean())
        if lift < 24:                       # brighter than what it sits on
            continue
        if sur.std() > 58:                  # on cloth, not in clutter
            continue
        out.append({"x": cx, "y": cy, "bw": int(bw), "bh": int(bh),
                    "r": float(r / 2.0), "a": 1,
                    "lift": round(lift, 1), "fill": round(float(fill), 3),
                    "score": round(min(1.0, lift / 90.0), 3)})
    return out


def worker(arg):
    path, lo, hi = arg
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          bufsize=w * h * 3 * 8)
    n = w * h * 3
    i, res = 0, {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi:
            break
        if i >= lo:
            d = strokes(np.frombuffer(b, np.uint8).reshape(h, w, 3))
            if d:
                res[str(i)] = d
        i += 1
    pr.stdout.close()
    pr.kill()
    return res


if __name__ == "__main__":
    mp.freeze_support()
    vid, outp = sys.argv[1], sys.argv[2]
    w, h, N = probe(vid)
    J = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    step = (N + J - 1) // J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k + step)) for k in range(0, N, step)])
    res = {}
    for p in parts:
        res.update(p)
    json.dump(res, open(outp, "w"))
    print("frames=%d det_frames=%d spots=%d" % (N, len(res), sum(len(v) for v in res.values())))
