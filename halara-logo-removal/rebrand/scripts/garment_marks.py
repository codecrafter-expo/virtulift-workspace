"""Find the brand marks printed on the garments, in one pass.

Reusing mark2 and filtering its output did not work: it scores every candidate
against a template of the ROUNDEL form of the mark, and most of the marks in
this clip are the bare glyph printed straight onto the fabric at whatever scale
and rotation the folded garment happens to present. At thr 0.34 it returned 2032
spots and still missed the marks that are plainly visible at f152, f420 and
f460, so no amount of filtering its output could recover them.

This detects what is actually on screen - a small bright mark on smooth
legging fabric - and decides by context rather than by resemblance:

    the mark      compact, brighter than the cloth, low saturation
    the cloth     smooth, desaturated, mid-to-dark

and rejects the look-alikes by what surrounds them:

    teeth, nails, fingers   immediate surround is skin-hued
    the hang tag            surround is green (the tag stamp covers it anyway)
    the reply sticker       sits on a large flat near-white panel
    hair, backgrounds       surround is textured

The surround is measured on a close annulus, not the whole neighbourhood: she is
holding the garments, so a hand is adjacent to most marks, and testing the wider
area rejected the real ones for being near a hand rather than on one.

Thresholds lean hard towards recall, because the two kinds of error are not
remotely equal here. A false positive lands on plain smooth legging fabric,
where the repair is invisible; a miss leaves a competitor's mark in a paid ad.
The tests that matter are therefore the ones that keep the repair OFF skin,
hair and the reply sticker - those are the only places a wrong erase would
show - and everything else is left loose.
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def find(f):
    """Union of two scales. The clip carries the mark in two sizes - a small
    printed glyph and a larger disc badge - and one local baseline cannot serve
    both. At 51x51 a 35px disc dominates its own neighbourhood, lifting the
    baseline until the disc fails its own threshold (the badges at f60 never
    became components at all). Widening to 141x141 finds those but lets so many
    pixels through that the glyphs merge into blobs that fail the size test.
    So run both and merge, dropping duplicates by proximity."""
    out = []
    seen = []
    for win in (51, 141):
        for d in _find_at(f, win):
            if any((d["x"] - s[0]) ** 2 + (d["y"] - s[1]) ** 2 < (0.7 * s[2]) ** 2
                   for s in seen):
                continue
            seen.append((d["x"], d["y"], max(d["bw"], d["bh"])))
            out.append(d)
    out.sort(key=lambda d: -d["lift"])
    return out[:14]


def _find_at(f, win):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    H = hsv[:, :, 0].astype(np.int16)
    S = hsv[:, :, 1].astype(np.int16)
    V = hsv[:, :, 2].astype(np.int16)
    loc = cv2.blur(V.astype(np.float32), (win, win))
    bright = ((V.astype(np.float32) > loc + 18) & (S < 120) & (V > 95)).astype(np.uint8)
    if bright.sum() < 40:
        return []
    glued = cv2.morphologyEx(bright, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(glued, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < 36 or a > 6500:
            continue
        if bw < 6 or bh < 6 or bw > 150 or bh > 150:
            continue
        ar = bw / float(bh)
        if ar < 0.25 or ar > 4.0:
            continue
        cx, cy = int(x + bw / 2), int(y + bh / 2)
        ri = max(4, int(max(bw, bh) * 0.55))
        p = int(ri * 2.1) + 6
        rx0, ry0 = max(0, cx - p), max(0, cy - p)
        rx1, ry1 = min(w, cx + p), min(h, cy + p)
        if rx1 - rx0 < 12 or ry1 - ry0 < 12:
            continue
        shape = (ry1 - ry0, rx1 - rx0)
        im = np.zeros(shape, np.uint8)
        cv2.circle(im, (cx - rx0, cy - ry0), ri, 1, -1)
        rm = np.zeros(shape, np.uint8)
        cv2.circle(rm, (cx - rx0, cy - ry0), int(ri * 1.9) + 3, 1, -1)
        cv2.circle(rm, (cx - rx0, cy - ry0), int(ri * 1.2) + 1, 0, -1)
        inner, ring = im.astype(bool), rm.astype(bool)
        if inner.sum() < 12 or ring.sum() < 50:
            continue
        sV, sS, sH = V[ry0:ry1, rx0:rx1], S[ry0:ry1, rx0:rx1], H[ry0:ry1, rx0:rx1]
        iV, rV, rS, rH = sV[inner], sV[ring], sS[ring], sH[ring]
        lift = float(iV.mean() - rV.mean())
        if lift < 17:
            continue
        skin = (((rH <= 25) | (rH >= 170)) & (rS >= 28) & (rV >= 70))
        # A tooth or a fingernail has a PREDOMINANTLY skin surround; a glyph on
        # a garment held up beside her cheek has only a partly skin surround.
        # At 0.34 this test was rejecting the second case, which is why marks
        # near the right edge of frame kept surviving the render.
        if skin.mean() > 0.55:
            continue
        green = (rH >= 42) & (rH <= 88) & (rS >= 40)
        if green.mean() > 0.40:
            continue
        if float(rV.mean()) > 200 and float(rS.mean()) < 45:
            continue
        if float(rV.std()) > 52:
            continue
        out.append({"x": cx, "y": cy, "bw": int(bw), "bh": int(bh),
                    "r": float(max(bw, bh) / 2.0), "lift": round(lift, 1),
                    "ring_v": round(float(rV.mean()), 1),
                    "ring_sd": round(float(rV.std()), 1),
                    "skin": round(float(skin.mean()), 2)})
    out.sort(key=lambda d: -d["lift"])
    return out            # the union in find() does the capping


def worker(arg):
    path, lo, hi = arg
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                          bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi:
            break
        if i >= lo:
            d = find(np.frombuffer(b, np.uint8).reshape(h, w, 3))
            if d:
                res[str(i)] = d
        i += 1
    pr.stdout.close()
    pr.wait()
    return res


def main():
    vid, outp = sys.argv[1], sys.argv[2]
    place_p = sys.argv[3] if len(sys.argv) > 3 else None
    w, h, N = probe(vid)
    J = 8
    step = (N + J - 1) // J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k + step)) for k in range(0, N, step)])
    res = {}
    for p in parts:
        res.update(p)

    dropped = 0
    if place_p and os.path.exists(place_p):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blockart
        place = json.load(open(place_p))
        for k in list(res):
            p = place.get(k)
            if not p:
                continue
            q = blockart.block_quad(p["cx"], p["cy"], 1.0, p["angle"],
                                    p["w"], p["h"]).astype(np.float32)
            keep = [d for d in res[k]
                    if cv2.pointPolygonTest(q, (float(d["x"]), float(d["y"])), False) < 0]
            dropped += len(res[k]) - len(keep)
            if keep:
                res[k] = keep
            else:
                del res[k]

    json.dump(res, open(outp, "w"))
    per = [len(v) for v in res.values()]
    print(f"frames={N} with_marks={len(res)} spots={sum(per)} "
          f"(dropped {dropped} sitting on the tag) "
          f"max/frame={max(per) if per else 0} mean={np.mean(per):.2f}" if per else "none")
    print("-> " + outp)


if __name__ == "__main__":
    mp.freeze_support()
    main()
