"""Full-resolution look at named frames, with the frame's own coordinates on it.

The sweep answers "is there a mark, and roughly when". It cannot answer "where",
because each tile is a resized crop of a pose box that moves frame to frame, so
a position read off a tile means nothing in frame coordinates.

This closes that gap: the same pose region, not resized down but enlarged, with
a labelled grid drawn in the frame's own coordinate system. A box read off this
image can be used directly in a paint list - no mapping, no arithmetic, and no
chance of the scale error that would leave a mark half covered.

A sighting can come from any of the three sweep bands, and each band looks at
a different region, so the zoom has to crop the region the sighting came from:
--band=garment (hip to knee, the default), --band=torso (shoulders to hip) or
--band=full (the whole frame, for the wide band's large objects). Cropping a
torso sighting to the garment box would show the reviewer a different part of
the body and invite a confident "not real" about a mark that is really there.

Usage: zoomfr.py VID F_LO F_HI [outdir] [video_path] [--band=garment|torso|full]
"""
import os, sys, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)              # -I drops the script dir from sys.path
import gsweep

VID = os.path.join(HERE, "videos")
W = os.path.join(HERE, "work")
MAXF = 10                             # at most this many frames per call
PAD = 0.16                            # grow the pose box, marks sit near its edge
GRID = 25                             # source pixels between grid lines
TARGET = 760                          # output width


def pick(lo, hi):
    """At most MAXF frames spread across the range, endpoints included."""
    lo, hi = int(lo), int(hi)
    if hi <= lo:
        return [lo]
    n = min(MAXF, hi - lo + 1)
    return sorted({int(round(lo + k * (hi - lo) / (n - 1))) for k in range(n)})


def grab(path, want):
    """Decode only the wanted frames.

    Reading every frame up to the last one asked for and throwing almost all of
    them away costs a full-resolution copy per frame on the Python side - over a
    thousand of them for a sighting late in a video, with ten of these running at
    once. The select filter does the discarding inside ffmpeg instead.

    It filters on absolute frame number n with no input seek, so the k-th frame
    that comes out is exactly the k-th of sorted(want). Seeking first would be
    faster still and would renumber n from the seek point, which is how a box
    ends up attributed to the wrong frame.
    """
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    order = sorted(want)
    sel = "+".join("eq(n\\,%d)" % f for f in order)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path,
                            "-vf", "select='%s'" % sel, "-vsync", "0",
                            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           bufsize=w * h * 3 * 4)
    n = w * h * 3
    got = {}
    for fi in order:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        got[fi] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
    dec.stdout.close(); dec.kill()
    return got, w, h


def annotate(frame, box, fi):
    """Crop to box, enlarge, and draw the frame's own coordinates over it."""
    x0, y0, x1, y1 = box
    sub = frame[y0:y1, x0:x1]
    if sub.size == 0:
        return None
    # never shrink: a whole-frame crop is already wider than TARGET, and
    # resizing it down would undo the point of a full-resolution check.
    k = max(1.0, TARGET / float(x1 - x0))
    big = cv2.resize(sub, (int((x1 - x0) * k), int((y1 - y0) * k)),
                     interpolation=cv2.INTER_CUBIC)
    H, Wd = big.shape[:2]
    gx0 = int(np.ceil(x0 / GRID) * GRID)
    for gx in range(gx0, x1, GRID):
        px = int((gx - x0) * k)
        heavy = (gx % (GRID * 4) == 0)
        cv2.line(big, (px, 0), (px, H), (0, 230, 230) if heavy else (70, 90, 90),
                 1 if not heavy else 1)
        if heavy:
            cv2.putText(big, str(gx), (px + 2, 12), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 0, 0), 3)
            cv2.putText(big, str(gx), (px + 2, 12), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 230, 230), 1)
    gy0 = int(np.ceil(y0 / GRID) * GRID)
    for gy in range(gy0, y1, GRID):
        py = int((gy - y0) * k)
        heavy = (gy % (GRID * 4) == 0)
        cv2.line(big, (0, py), (Wd, py), (0, 230, 230) if heavy else (70, 90, 90), 1)
        if heavy:
            cv2.putText(big, str(gy), (3, py - 3), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 0, 0), 3)
            cv2.putText(big, str(gy), (3, py - 3), cv2.FONT_HERSHEY_SIMPLEX,
                        0.34, (0, 230, 230), 1)
    bar = np.full((26, Wd, 3), 18, np.uint8)
    cv2.putText(bar, "frame %d   x %d-%d   y %d-%d   grid %dpx"
                % (fi, x0, x1, y0, y1, GRID), (6, 18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    return np.vstack([bar, big])


def region(band, frame, last):
    """The band's own region for this frame, or the last good one."""
    h, w = frame.shape[:2]
    if band == "full":
        return (0, 0, w, h)
    if band == "torso":
        import bands
        r = bands.torso_roi(frame)
    else:
        r = gsweep.roi(frame)
    if r is None:
        return last if last else (0, h // 3, w, h)
    return r


def main(vid, lo, hi, outdir=None, path=None, band="garment"):
    path = path or os.path.join(VID, vid + ".mp4")
    outdir = outdir or os.path.join(W, "zoomfr", str(vid) + ("" if band == "garment"
                                                             else "_" + band))
    os.makedirs(outdir, exist_ok=True)
    frames = pick(lo, hi)
    got, w, h = grab(path, set(frames))
    made, last = [], None
    for fi in frames:
        if fi not in got:
            continue
        r = region(band, got[fi], last)
        last = r
        x0, y0, x1, y1 = r
        if band == "full":
            box = r
        else:
            dx, dy = int((x1 - x0) * PAD), int((y1 - y0) * PAD)
            box = (max(0, x0 - dx), max(0, y0 - dy), min(w, x1 + dx), min(h, y1 + dy))
        img = annotate(got[fi], box, fi)
        if img is None:
            continue
        dst = os.path.join(outdir, "f%05d.png" % fi)
        cv2.imwrite(dst, img)
        made.append(dst)
    for p in made:
        print(p)
    return made


if __name__ == "__main__":
    argv = [a for a in sys.argv[1:] if not a.startswith("--band=")]
    band = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--band=")),
                "garment")
    if band not in ("garment", "torso", "full"):
        raise SystemExit("band must be garment, torso or full - got %r" % band)
    main(argv[0], int(argv[1]), int(argv[2]),
         argv[3] if len(argv) > 3 else None,
         argv[4] if len(argv) > 4 else None, band)
