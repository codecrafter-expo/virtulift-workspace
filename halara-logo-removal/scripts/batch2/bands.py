"""Two more sweep bands, because the garment band does not see the whole shot.

The hip-to-knee sweep was built for a mark printed on leggings and it is good
at exactly that. It is also, by construction, blind to everything else in the
frame - and rank 41's Halara card is held up at chest height, well outside it.
That mark was found by the text reader, not by the sweep, which is luck: the
reader finds words, so a wordless butterfly glyph on a sports bra or a box on a
table would have been seen by neither.

So the shot gets two more bands:

  torso   shoulders to hip, the same treatment as the garment band and at a
          similar scale, for marks printed on tops, bras and jackets.

  wide    the whole frame at about 0.4x. A 20px glyph is hopeless at that
          scale and this band does not pretend otherwise; it is for the large
          things - packaging, labels, a laptop screen, a box - which are 80px
          and up and read perfectly well shrunk by half.

Stating that limit is the point. Between them the three bands cover small marks
on the lower body, small marks on the upper body, and large marks anywhere; a
small glyph on a shoe or in a mirror is outside all three, and the text reader
is the only thing that would catch it.

Usage: bands.py VID BAND [stride] [video_path] [outtag]   BAND = torso | wide
"""
import os, sys, subprocess
import numpy as np, cv2
import mediapipe as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep
import gsweep2
from gsweep import _pose, L_SHO, R_SHO, L_HIP, R_HIP

W = os.path.join(HERE, "work")
VID = os.path.join(HERE, "videos")
OUT = os.path.join(W, "bands"); os.makedirs(OUT, exist_ok=True)

TILE_W, TILE_H = 496, 544
COLS, ROWS = 3, 2
# The garment band reads a 20px mark at 0.90x and was measured findable there.
# The same 400x440 tile gave the torso band only 0.73x, because a shoulder-to-hip
# region is simply bigger than a hip-to-knee one and gets squeezed harder. Tiles
# per page is fixed at COLS*ROWS either way, so enlarging the tile costs no extra
# pages to review - only a larger page image - and buys back the missing scale.
WIDE_W, WIDE_H = 300, 520           # a 9:16 frame at about 0.4x
WIDE_COLS, WIDE_ROWS = 4, 2
STRIDE = 4
PAD = 0.12


def torso_roi(frame):
    """Shoulders to hip, with headroom: a chest logo sits high on the chest."""
    h, w = frame.shape[:2]
    img = mp.Image(image_format=mp.ImageFormat.SRGB,
                   data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    res = _pose.detect(img)
    if not res.pose_landmarks:
        return None
    lm = res.pose_landmarks[0]

    def pt(i):
        p = lm[i]
        return (p.x * w, p.y * h, getattr(p, "visibility", 1.0))

    shos = [pt(L_SHO), pt(R_SHO)]
    hips = [pt(L_HIP), pt(R_HIP)]
    if max(p[2] for p in shos) < 0.3:
        return None
    sy = np.mean([p[1] for p in shos if p[2] > 0.2] or [h * 0.3])
    hy = np.mean([p[1] for p in hips if p[2] > 0.2] or [sy + h * 0.25])
    y0 = sy - 0.30 * abs(hy - sy)
    y1 = hy + 0.12 * abs(hy - sy)
    xs = [p[0] for p in shos + hips if p[2] > 0.2]
    if not xs:
        return None
    cx = float(np.mean(xs))
    half = max(70.0, (max(xs) - min(xs)) * 0.80, abs(y1 - y0) * 0.50)
    x0, x1 = max(0, int(cx - half)), min(w, int(cx + half))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 - x0 < 24 or y1 - y0 < 24:
        return None
    return x0, y0, x1, y1


def main(vid, band, stride=STRIDE, path=None, tag="", tile=None):
    """tile=(w,h) overrides the default tile.

    The default is sized so the median video lands near 0.90x, the scale the
    garment band was measured findable at. A subject filmed close, or a broad
    pair of shoulders, makes the region bigger and the fit squeezes it harder -
    fourteen of the forty-four came out under 0.85x on one tile size. Those get
    re-run with a tile scaled by 0.90/their own median, which costs no extra
    pages because tiles per page is fixed; only the page image grows.
    """
    path = path or os.path.join(VID, vid + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    wide = (band == "wide")
    tw, th = tile if tile else ((WIDE_W, WIDE_H) if wide else (TILE_W, TILE_H))
    cols, rows_n = (WIDE_COLS, WIDE_ROWS) if wide else (COLS, ROWS)
    per = cols * rows_n

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    tiles, i, nopose, last, scales = [], 0, 0, None, []
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i % stride == 0:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            if wide:
                sub = f
            else:
                r = torso_roi(f)
                if r is None:
                    nopose += 1
                    r = last
                else:
                    last = r
                if r is None:
                    i += 1
                    continue
                x0, y0, x1, y1 = r
                dx, dy = int((x1 - x0) * PAD), int((y1 - y0) * PAD)
                sub = f[max(0, y0 - dy):min(h, y1 + dy), max(0, x0 - dx):min(w, x1 + dx)]
            if sub.size:
                t, k = gsweep2.fit(sub, tw - 2, th - 2)
                tiles.append((i, t))
                scales.append(k)
        i += 1
    dec.stdout.close(); dec.kill()

    made = []
    for page in range(0, len(tiles), per):
        chunk = tiles[page:page + per]
        rr = -(-len(chunk) // cols)
        img = np.full((rr * th, cols * tw, 3), 18, np.uint8)
        for q, (fi, t) in enumerate(chunk):
            r, c = divmod(q, cols)
            img[r * th + 1:r * th + th - 1, c * tw + 1:c * tw + tw - 1] = t
            cv2.putText(img, str(fi), (c * tw + 6, r * th + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 0, 0), 4)
            cv2.putText(img, str(fi), (c * tw + 6, r * th + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.58, (60, 255, 255), 1)
        for r in range(rr + 1):
            cv2.line(img, (0, r * th), (cols * tw, r * th), (70, 70, 70), 1)
        for c in range(cols + 1):
            cv2.line(img, (c * tw, 0), (c * tw, rr * th), (70, 70, 70), 1)
        dst = os.path.join(OUT, "%s%s_%s_p%02d.png" % (vid, tag, band, page // per))
        cv2.imwrite(dst, img)
        made.append(dst)
    mk = float(np.median(scales)) if scales else 0.0
    print("%s %s: %d tiles, %d page(s), %d without pose, median %.2fx "
          "(a 20px mark reads at ~%.0fpx)"
          % (vid, band, len(tiles), len(made), nopose, mk, 20 * mk), flush=True)
    return made


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2],
         int(sys.argv[3]) if len(sys.argv) > 3 else STRIDE,
         sys.argv[4] if len(sys.argv) > 4 else None,
         sys.argv[5] if len(sys.argv) > 5 else "",
         (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else None)
