"""Draw the discs a paint list would actually paint, on the frames it would paint them on.

Everything upstream of this has been checked as BOXES. The paint list is the
first thing expressed as DISCS - centre and radius, derived from a box - and
nothing has looked at that conversion. A box can sit correctly on the mark and
still produce a disc that misses it, because the radius comes from the box's
longer side and the centre from its midpoint: a box that is correct but loose
on one axis gives a disc offset from what it is supposed to cover.

This is also the last representation before the renderer. After this the marks
are gone and what is left is whatever the discs did.

So: sample frames across every video's paint list, draw each disc where it
would land, and put them on a sheet to be looked at. Samples are spread over
the whole of each video's painted frames rather than taken from the start,
because the start is the part every earlier instrument has already shown.

Usage: paintcheck.py PAINTDIR OUTDIR [per_video]
"""
import os, sys, json, glob
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review_build as RB
import blobtrack

PER = 6            # frames sampled per video
ZOOM = 5
HALF = 60          # half-width of the crop drawn on the sheet, in source pixels
COLS = 3

# Half-width of the window the AUTOMATED check measures in, which is not the
# same number and was measured rather than chosen. The top-hat detector needs
# enough background to establish a baseline and not so much that something
# brighter dominates it, and both failures are real:
#
#   +-60px   90 of 96 discs found - the five misses on rank 62 are a small
#            glyph on navy with pale pavement in the window, which lifts the
#            cut above it. The glyph is plainly there on the sheet.
#   +-25px   96 of 96.
#   +-12px   94 of 96 - now too tight, the glyph fills the window and there is
#            no background left to stand out against.
#
# Bracketed on both sides, so 25 is a measured optimum and not a lucky guess.
# Worth remembering which instrument was wrong here: the agent reading the
# sheet was right about rank 62 and this check was wrong, which is the reverse
# of the usual direction and the reason the sheet stays in the loop.
PROBE = 25
A_MIN, A_MAX = 6, 400


def cell(frame, d, label):
    x, y, r = int(d["x"]), int(d["y"]), int(round(d["r"]))
    h, w = frame.shape[:2]
    x0, y0 = max(0, x - HALF), max(0, y - HALF)
    x1, y1 = min(w, x + HALF), min(h, y + HALF)
    sub = frame[y0:y1, x0:x1].copy()
    if sub.size == 0:
        return None
    big = cv2.resize(sub, (sub.shape[1] * ZOOM, sub.shape[0] * ZOOM),
                     interpolation=cv2.INTER_NEAREST)
    cv2.circle(big, ((x - x0) * ZOOM, (y - y0) * ZOOM), r * ZOOM, (0, 230, 255), 2)
    bar = np.full((24, big.shape[1], 3), 16, np.uint8)
    cv2.putText(bar, label, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (60, 255, 255), 1)
    return np.vstack([bar, big])


def has_mark(frame, d):
    """Is there a mark-sized bright blob inside the disc this would paint?"""
    x, y, r = int(d["x"]), int(d["y"]), int(round(d["r"]))
    w = r + PROBE
    h, wd = frame.shape[:2]
    x0, y0 = max(0, x - w), max(0, y - w)
    sub = frame[y0:min(h, y + w), x0:min(wd, x + w)]
    if sub.size == 0:
        return False
    g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for b in blobtrack.blobs(g, x0, y0):
        if ((b["x"] - x) ** 2 + (b["y"] - y) ** 2) ** 0.5 <= r                 and A_MIN <= b["area"] <= A_MAX:
            return True
    return False


def main(paintdir, outdir, per=PER):
    os.makedirs(outdir, exist_ok=True)
    made, empty, checked = [], [], 0
    for p in sorted(glob.glob(os.path.join(paintdir, "*.json"))):
        vid = os.path.basename(p)[:-5]
        if vid.startswith("_"):
            continue
        det = json.load(open(p, encoding="utf-8"))
        if not det:
            continue
        frames = sorted(int(f) for f in det)
        # spread across the whole run, not the first few
        idx = sorted({0, len(frames) - 1} |
                     {round(i * (len(frames) - 1) / max(1, per - 1))
                      for i in range(per)})
        pick = [frames[i] for i in idx][:per]
        src = os.path.join(HERE, "videos", vid + ".mp4")
        if not os.path.exists(src):
            print("  no source for", vid)
            continue
        got = RB.grab(src, pick)
        cells = []
        for f in pick:
            fr = got.get(f)
            if fr is None:
                continue
            for d in det[str(f)][:1]:
                checked += 1
                mark = has_mark(fr, d)
                if not mark:
                    empty.append((vid, f, int(round(d["r"]))))
                c = cell(fr, d, "%s f%d r=%d%s"
                         % (vid[-6:], f, int(round(d["r"])),
                            "" if mark else "   NO BLOB FOUND"))
                if c is not None:
                    cells.append(c)
        if not cells:
            continue
        rows = []
        for s in range(0, len(cells), COLS):
            grp = cells[s:s + COLS]
            hgt = max(c.shape[0] for c in grp)
            grp = [np.vstack([c, np.full((hgt - c.shape[0], c.shape[1], 3), 16, np.uint8)])
                   if c.shape[0] < hgt else c for c in grp]
            rows.append(np.hstack(grp))
        wid = max(r.shape[1] for r in rows)
        rows = [np.hstack([r, np.full((r.shape[0], wid - r.shape[1], 3), 16, np.uint8)])
                if r.shape[1] < wid else r for r in rows]
        dst = os.path.join(outdir, vid + "_paint.png")
        cv2.imwrite(dst, np.vstack(rows))
        made.append((vid, len(frames), len(cells), dst))
        print("  %s  %d painted frame(s), %d sampled -> %s"
              % (vid, len(frames), len(cells), os.path.basename(dst)), flush=True)
    print("\n%d sheet(s) in %s" % (len(made), outdir))
    return made


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2],
         int(sys.argv[3]) if len(sys.argv) > 3 else PER)
