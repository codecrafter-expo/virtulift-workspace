"""Detect the printed brand mark by what it physically is, not by a canonical disc.

The roundel detectors tuned earlier look for a pale DISC and report its radius.
On this clip that fails twice over: some garments carry the glyph printed
straight onto the fabric with no disc at all, and where there is a disc the
glyph overhangs it, so a paint sized to the disc leaves the strokes behind.

So detect the MARK: a compact cluster of near-white, low-saturation pixels that
is much brighter than the fabric around it, and return its true extent. The
caller paints the extent, not a nominal radius.

Usage: whitemark.py VIDEO OUT.json [--qc sheet.png]
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp

MIN_A, MAX_A = 120, 9000      # glyph is small; skin/garment panels are not
MAX_FILL = 0.92               # a solid white rectangle is a caption, not a glyph


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def marks(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    V, S = hsv[:,:,2].astype(np.int16), hsv[:,:,1].astype(np.int16)
    # "white": bright and unsaturated
    white = ((V > 150) & (S < 72)).astype(np.uint8)
    if white.sum() < MIN_A:
        return []
    # local contrast: the mark must stand well clear of its own neighbourhood,
    # which kills blown-out skin and evenly lit pale backgrounds
    loc = cv2.blur(hsv[:,:,2].astype(np.float32), (61, 61))
    white &= (hsv[:,:,2].astype(np.float32) > loc + 38).astype(np.uint8)
    # merge the separate strokes of the glyph into one component
    glued = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((9,9),np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(glued, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < MIN_A or a > MAX_A:
            continue
        if bw < 12 or bh < 10 or bw > w*0.5 or bh > h*0.33:
            continue
        ar = bw / float(bh)
        if ar < 0.5 or ar > 4.0:            # the mark is wider than tall, not a streak
            continue
        if a / float(bw*bh) > MAX_FILL:     # solid block = sticker/caption, handled elsewhere
            continue
        # must sit on fabric: the ring around it is darker and reasonably uniform
        px, py = max(0,x-bw//2), max(0,y-bh//2)
        qx, qy = min(w,x+bw+bw//2), min(h,y+bh+bh//2)
        ring = hsv[py:qy, px:qx, 2].astype(np.float32)
        inner = np.zeros(ring.shape, bool)
        inner[y-py:y-py+bh, x-px:x-px+bw] = True
        outer = ring[~inner]
        if outer.size < 60:
            continue
        if ring[inner].mean() - outer.mean() < 42:
            continue
        # The mark is STRUCTURED; a nail, a tooth, an eyebrow or a skin highlight
        # is a single smooth blob. Two polarities count as structure:
        #   disc version - a white disc with the dark glyph punched into it, so
        #                  the white region has internal dark holes;
        #   printed version - the glyph straight on the fabric, so the unglued
        #                  mask holds several separate strokes.
        sub = white[y:y+bh, x:x+bw]
        ns, _, st, _ = cv2.connectedComponentsWithStats(sub, 8)
        strokes = sum(1 for k in range(1, ns) if st[k, 4] >= 25)
        solid = cv2.morphologyEx(glued[y:y+bh, x:x+bw], cv2.MORPH_CLOSE,
                                 np.ones((max(3,bw//3)|1, max(3,bh//3)|1), np.uint8))
        holes = int(solid.sum()) - int(glued[y:y+bh, x:x+bw].sum())
        hole_frac = holes / float(max(1, int(solid.sum())))
        if strokes < 2 and hole_frac < 0.10:
            continue
        out.append({"x": int(x+bw/2), "y": int(y+bh/2), "bw": int(bw), "bh": int(bh),
                    "area": int(a), "contrast": float(ring[inner].mean()-outer.mean()),
                    "strokes": int(strokes), "holes": round(float(hole_frac), 3)})
    return out


def worker(arg):
    path, lo, hi = arg
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo",
                           "-pix_fmt","bgr24","-"], stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi: break
        if i >= lo:
            f = np.frombuffer(b,np.uint8).reshape(h,w,3)
            m = marks(f)
            if m: res[str(i)] = m
        i += 1
    pr.stdout.close(); pr.wait()
    return res


if __name__ == "__main__":
    mp.freeze_support()
    vid, outp = sys.argv[1], sys.argv[2]
    w, h, N = probe(vid)
    J = 8; step = (N + J - 1)//J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k+step)) for k in range(0, N, step)])
    res = {}
    for p in parts: res.update(p)
    json.dump(res, open(outp,"w"))
    print(f"frames={N} det_frames={len(res)} spots={sum(len(v) for v in res.values())}")
