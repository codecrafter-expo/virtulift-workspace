"""High-magnification look at the front-centre gusset region, frame coords on it.

Crops the upper-central part of the pose garment box (where a V waistband seam
converges) and enlarges it hard, so a 2-4px speck is judged at ~8x rather than
at the 1.5x zoomfr gives.
"""
import os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep
import zoomfr

GRID = 10
TARGET = 1000


def annot(frame, box, fi):
    x0, y0, x1, y1 = box
    sub = frame[y0:y1, x0:x1]
    if sub.size == 0:
        return None
    k = max(1.0, TARGET / float(x1 - x0))
    big = cv2.resize(sub, (int((x1 - x0) * k), int((y1 - y0) * k)),
                     interpolation=cv2.INTER_NEAREST)
    H, Wd = big.shape[:2]
    for gx in range(int(np.ceil(x0 / GRID) * GRID), x1, GRID):
        px = int((gx - x0) * k)
        heavy = (gx % (GRID * 5) == 0)
        if heavy:
            cv2.line(big, (px, 0), (px, H), (0, 230, 230), 1)
            cv2.putText(big, str(gx), (px + 2, 12), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 0, 0), 3)
            cv2.putText(big, str(gx), (px + 2, 12), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 230, 230), 1)
    for gy in range(int(np.ceil(y0 / GRID) * GRID), y1, GRID):
        py = int((gy - y0) * k)
        heavy = (gy % (GRID * 5) == 0)
        if heavy:
            cv2.line(big, (0, py), (Wd, py), (0, 230, 230), 1)
            cv2.putText(big, str(gy), (3, py - 3), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 0, 0), 3)
            cv2.putText(big, str(gy), (3, py - 3), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 230, 230), 1)
    bar = np.full((24, Wd, 3), 18, np.uint8)
    cv2.putText(bar, "frame %d  x %d-%d  y %d-%d  grid %dpx  %.1fx"
                % (fi, x0, x1, y0, y1, GRID, k), (6, 17),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
    return np.vstack([bar, big])


def main(vid, frames, outdir, path=None):
    path = path or os.path.join(HERE, "videos", str(vid) + ".mp4")
    os.makedirs(outdir, exist_ok=True)
    got, w, h = zoomfr.grab(path, set(frames))
    last = None
    made = []
    for fi in sorted(frames):
        if fi not in got:
            continue
        fr = got[fi]
        r = gsweep.roi(fr) or last
        if r is None:
            continue
        last = r
        x0, y0, x1, y1 = r
        bw, bh = x1 - x0, y1 - y0
        cx = (x0 + x1) // 2
        fx0,fx1,fy0,fy1 = [float(v) for v in os.environ.get("ZZBOX","-0.30,0.30,-0.12,0.40").split(",")]
        bx0 = max(0, cx + int(bw * fx0))
        bx1 = min(w, cx + int(bw * fx1))
        by0 = max(0, y0 + int(bh * fy0))
        by1 = min(h, y0 + int(bh * fy1))
        img = annot(fr, (bx0, by0, bx1, by1), fi)
        if img is None:
            continue
        dst = os.path.join(outdir, "g%05d.png" % fi)
        cv2.imwrite(dst, img)
        made.append(dst)
    for p in made:
        print(p)


if __name__ == "__main__":
    vid = sys.argv[1]
    frames = [int(a) for a in sys.argv[2].split(",")]
    out = sys.argv[3]
    main(vid, frames, out, sys.argv[4] if len(sys.argv) > 4 else None)
