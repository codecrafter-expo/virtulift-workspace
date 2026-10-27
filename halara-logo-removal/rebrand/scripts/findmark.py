"""Locate the Halara wordmark in every frame by matching the wordmark itself.

Three indirect routes were tried first and each failed in its own way:

  Colour-segmenting the card stops at the highlight. Under the ring light half
  the card blows out to the same pale value as the leggings behind it, so the
  mask either ends mid-card or runs into the garment.

  Growing the mask into pale regions merged the card with the creator's sage
  sweatshirt and printed the new name on her chest.

  ECC-tracking the card locked onto the dark legging strip beside it and
  reported cc 0.94-0.96 while being completely wrong - a detector confident
  about the wrong object, which is the failure mode this job keeps producing.

So match the thing being replaced. The wordmark is the highest-contrast feature
in the shot and it is what has to be covered, so finding it directly answers the
only question that matters. TM_CCOEFF_NORMED is invariant to linear brightness
change, which is what overexposure mostly is, and searching scale and rotation
handles the card being waved about.

Every hit is then checked for green around it, because a correlation score on
its own has already been shown to mean nothing here.
"""
import sys, os, json, subprocess
import numpy as np, cv2
import multiprocessing as mp

SCALES = (0.55, 0.7, 0.85, 1.0, 1.18, 1.4, 1.65, 1.95)
ANGLES = (-30, -22, -15, -8, 0, 8, 15, 22, 30)


def probe(p):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames","-of","json",p],
        capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def rot(img, ang):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w/2, h/2), ang, 1.0)
    cos, sin = abs(M[0,0]), abs(M[0,1])
    nw, nh = int(h*sin + w*cos), int(h*cos + w*sin)
    M[0,2] += nw/2 - w/2; M[1,2] += nh/2 - h/2
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_AREA, borderValue=0)


def greenish(f, cx, cy, r):
    """Is there card around this point? Hue, not saturation: the pale card keeps
    its green hue (around 60-66) while its saturation collapses to ~13."""
    h, w = f.shape[:2]
    x0, y0 = max(0, int(cx-r)), max(0, int(cy-r))
    x1, y1 = min(w, int(cx+r)), min(h, int(cy+r))
    if x1-x0 < 6 or y1-y0 < 6:
        return 0.0
    hsv = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:,:,0], hsv[:,:,1], hsv[:,:,2]
    ok = (H >= 45) & (H <= 85) & (V >= 55)
    return float(ok.mean())


def worker(arg):
    path, lo, hi, tpl_png, thr = arg
    tpl0 = cv2.imread(tpl_png, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    bank = []
    for sc in SCALES:
        t = cv2.resize(tpl0, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        for an in ANGLES:
            tr = rot(t, an)
            if tr.shape[0] < 8 or tr.shape[1] < 8:
                continue
            bank.append((sc, an, tr))
    w, h, _ = probe(path)
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; res = {}
    while True:
        b = pr.stdout.read(n)
        if len(b) < n or i >= hi: break
        if i >= lo:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            g = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0,0), 1.0).astype(np.float32)
            best = (0.0, None, None, None)
            for sc, an, t in bank:
                if t.shape[0] >= h or t.shape[1] >= w:
                    continue
                r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
                _, mv, _, ml = cv2.minMaxLoc(r)
                if mv > best[0]:
                    best = (mv, (ml[0] + t.shape[1]/2, ml[1] + t.shape[0]/2), sc, an)
            if best[0] >= thr and best[1] is not None:
                cx, cy = best[1]
                gr = greenish(f, cx, cy, max(18, 0.6*tpl0.shape[1]*best[2]))
                res[str(i)] = {"score": round(float(best[0]), 4), "cx": round(cx, 1),
                               "cy": round(cy, 1), "scale": best[2], "angle": best[3],
                               "green": round(gr, 3)}
        i += 1
    pr.stdout.close(); pr.wait()
    return res


def main():
    vid, tpl_png, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    thr = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
    w, h, N = probe(vid)
    J = 8; step = (N + J - 1)//J
    with mp.Pool(J) as pool:
        parts = pool.map(worker, [(vid, k, min(N, k+step), tpl_png, thr)
                                  for k in range(0, N, step)])
    res = {}
    for p in parts: res.update(p)
    json.dump(res, open(outp, "w"), indent=0)
    sc = np.array([v["score"] for v in res.values()])
    gr = np.array([v["green"] for v in res.values()])
    print(f"frames={N} hits={len(res)}")
    if len(sc):
        for q in (10, 50, 90, 99):
            print("  score p%-3d %.3f    green p%-3d %.3f" % (q, np.percentile(sc, q),
                                                             q, np.percentile(gr, q)))
        good = [k for k, v in res.items() if v["green"] >= 0.45]
        print(f"  with green>=0.45: {len(good)}")


if __name__ == "__main__":
    mp.freeze_support()
    main()
