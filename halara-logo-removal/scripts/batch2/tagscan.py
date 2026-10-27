"""Find the Halara hang tag by its colour, not by reading it.

OCR reads the wordmark on 209 of 613 frames; the tag is physically present on
many more, because motion blur and oblique angles defeat the reader long before
they defeat a viewer. Masking only what OCR could read would leave the brand on
screen in every frame it was merely blurry.

The tag is a saturated green card. The creator's sweatshirt is also green but
far less saturated (S around 19 against the tag's 60-130), so saturation
separates them cleanly and the sweatshirt's own white lettering is left alone.

Usage: tagscan.py VIDEO OUT.json
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp

H_LO, H_HI = 33, 92
S_MIN = 52
V_LO, V_HI = 55, 252
MIN_AREA = 900


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def tags(f):
    h, w = f.shape[:2]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    m = ((H >= H_LO) & (H <= H_HI) & (S >= S_MIN) & (V >= V_LO) & (V <= V_HI)).astype(np.uint8)
    if m.sum() < MIN_AREA:
        return []
    # close hard: the white type punches big holes in the card, and the card is
    # one object even when the lettering splits it into bands
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = stats[i]
        if a < MIN_AREA: continue
        if bw < 24 or bh < 24: continue
        if bw > w*0.8 or bh > h*0.8: continue
        fill = a / float(bw*bh)
        if fill < 0.34: continue                 # a card is solid, not a scatter
        out.append({"box": [int(x), int(y), int(x+bw), int(y+bh)],
                    "area": int(a), "fill": round(float(fill), 3)})
    out.sort(key=lambda d: -d["area"])
    return out[:3]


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
            d = tags(np.frombuffer(b, np.uint8).reshape(h, w, 3))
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
    ks = sorted(int(k) for k in res)
    print(f"frames={N} tag_frames={len(ks)} ({100.0*len(ks)/N:.0f}%)")
    if ks:
        gaps = [(a, b) for a, b in zip(ks, ks[1:]) if b-a > 1]
        print("missing runs:", [(a+1, b-1) for a, b in gaps if b-a > 3][:20])
