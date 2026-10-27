"""The garment sweep again, at a scale where the mark can actually be found.

The first sweep claimed it showed a 20px mark at about 60px. Measured against
the one confirmed example, it does not: the hip-to-knee box runs about 300px
wide and is squeezed into a 132px tile, so the mark lands at roughly 9px. The
calibration card built from that sweep makes the point - in the unringed row the
mark is a speck indistinguishable from a seam highlight, and it is only findable
once the ringed row below says where to look.

Shipping that to a reviewer would have produced a clean report from an
instrument that cannot see the thing, which is the failure this whole pass
exists to stop. So: 304px tiles, twelve to a page. The region is unchanged, the
mark arrives at about 20px, and the cost is roughly six times the pages.

Usage: gsweep2.py VID [stride] [video_path] [outtag]
"""
import os, sys, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep
from gsweep import roi                 # same region; only the rendering changes

W = os.path.join(HERE, "work")
VID = os.path.join(HERE, "videos")
OUT = os.path.join(W, "gsweep2"); os.makedirs(OUT, exist_ok=True)

TILE_W, TILE_H = 400, 440          # portrait: the hip-to-knee region is tall
COLS, ROWS = 3, 2
PER = COLS * ROWS
STRIDE = 4
PAD = 0.12                             # the first sweep clipped the outer thigh


def fit(sub, tw, th):
    """Resize to fit the tile, letterboxed, so nothing is squashed.

    A square tile was height-limited against a region that is taller than it is
    wide, which cost a third of the scale for nothing; the tile now matches the
    region's shape, so the limit is the region itself.
    """
    h, w = sub.shape[:2]
    k = min(tw / float(w), th / float(h))
    rs = cv2.resize(sub, (max(1, int(w * k)), max(1, int(h * k))),
                    interpolation=cv2.INTER_CUBIC)
    out = np.full((th, tw, 3), 24, np.uint8)
    y = (th - rs.shape[0]) // 2
    x = (tw - rs.shape[1]) // 2
    out[y:y + rs.shape[0], x:x + rs.shape[1]] = rs
    return out, k


def main(vid, stride=STRIDE, path=None, tag=""):
    path = path or os.path.join(VID, vid + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    tiles, i, nopose, last = [], 0, 0, None
    scales = []
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i % stride == 0:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            r = roi(f)
            if r is None:
                nopose += 1
                r = last if last else (0, h // 3, w, h)
            else:
                last = r
            x0, y0, x1, y1 = r
            dx, dy = int((x1 - x0) * PAD), int((y1 - y0) * PAD)
            x0, y0 = max(0, x0 - dx), max(0, y0 - dy)
            x1, y1 = min(w, x1 + dx), min(h, y1 + dy)
            sub = f[y0:y1, x0:x1]
            if sub.size:
                t, k = fit(sub, TILE_W - 2, TILE_H - 2)
                tiles.append((i, t))
                scales.append(k)
        i += 1
    dec.stdout.close(); dec.kill()

    made = []
    for page in range(0, len(tiles), PER):
        chunk = tiles[page:page + PER]
        rows = -(-len(chunk) // COLS)
        img = np.full((rows * TILE_H, COLS * TILE_W, 3), 18, np.uint8)
        for q, (fi, t) in enumerate(chunk):
            r, c = divmod(q, COLS)
            img[r * TILE_H + 1:r * TILE_H + TILE_H - 1,
                c * TILE_W + 1:c * TILE_W + TILE_W - 1] = t
            cv2.putText(img, str(fi), (c * TILE_W + 6, r * TILE_H + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 0, 0), 4)
            cv2.putText(img, str(fi), (c * TILE_W + 6, r * TILE_H + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.58, (60, 255, 255), 1)
        for r in range(rows + 1):
            cv2.line(img, (0, r * TILE_H), (COLS * TILE_W, r * TILE_H), (70, 70, 70), 1)
        for c in range(COLS + 1):
            cv2.line(img, (c * TILE_W, 0), (c * TILE_W, rows * TILE_H), (70, 70, 70), 1)
        dst = os.path.join(OUT, "%s%s_p%02d.png" % (vid, tag, page // PER))
        cv2.imwrite(dst, img)
        made.append(dst)
    mk = float(np.median(scales)) if scales else 0.0
    print("%s: %d frames, stride %d -> %d tiles, %d page(s), %d without pose, "
          "median scale %.2fx (a 20px mark reads at ~%.0fpx)"
          % (vid, i, stride, len(tiles), len(made), nopose, mk, 20 * mk), flush=True)
    return made


if __name__ == "__main__":
    main(sys.argv[1],
         int(sys.argv[2]) if len(sys.argv) > 2 else STRIDE,
         sys.argv[3] if len(sys.argv) > 3 else None,
         sys.argv[4] if len(sys.argv) > 4 else "")
