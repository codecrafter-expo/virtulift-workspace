"""Turn two cell labels into a box, then track the mark across its range.

cellzoom asks where the mark is in the only form that has survived measurement:
a cell label. This takes the two labels, converts them to pixels - in code, from
the JSON cellzoom wrote, so no number was ever read by eye - snaps to the bright
blob inside that cell, and hands the result to the tracker as a seed.

The snap is small by construction: after two passes the cell is about 11x23
source pixels, so there is nothing in it to confuse a blob search. That is the
difference from the earlier attempt, which searched a 286-pixel box and found a
chrome rail.

Usage: cellbox.py VID FRAME CELL1 CELL2 [--track=f0,f1] [--out=path]
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zoomfr, blobtrack, movemask

MARGIN = 1.25         # grow the final cell before the blob search
BOXPAD = 7


def resolve(vid, fi, c1, c2):
    stem = os.path.join(HERE, "work", "cellzoom", "%s_f%05d" % (vid, fi))
    j1 = stem + ".json"
    j2 = "%s_%s.json" % (stem, c1.strip().upper())
    for p in (j1, j2):
        if not os.path.exists(p):
            raise SystemExit("missing %s - run cellzoom for this frame first" % p)
    cells = json.load(open(j2))["cells"]
    key = c2.strip().upper()
    if key not in cells:
        raise SystemExit("no cell %r in the second pass" % key)
    return cells[key]


def snap(vid, fi, box, path=None):
    path = path or os.path.join(HERE, "videos", str(vid) + ".mp4")
    got, W, H = zoomfr.grab(path, {int(fi)})
    f = got.get(int(fi))
    if f is None:
        raise SystemExit("frame %s not decoded" % fi)
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    hw = max(14.0, (box[2] - box[0]) * MARGIN / 2)
    hh = max(14.0, (box[3] - box[1]) * MARGIN / 2)
    x0, y0 = int(max(0, cx - hw)), int(max(0, cy - hh))
    x1, y1 = int(min(W, cx + hw)), int(min(H, cy + hh))
    g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    cands = blobtrack.blobs(g, x0, y0)
    if not cands:
        # nothing compact and bright in the cell: keep the cell itself, which is
        # small enough to paint, and say so rather than inventing a tighter box
        return [x0, y0, x1, y1], None
    # Nearest to the named cell, not brightest in the window. Picking by
    # contrast put the box on a bright garment edge 20px away that outshone the
    # glyph, and everything downstream then followed the edge.
    ccx, ccy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    b = min(cands, key=lambda c: (c["x"] - ccx) ** 2 + (c["y"] - ccy) ** 2)
    r = max(b["w"], b["h"]) / 2.0 + BOXPAD
    return [int(b["x"] - r), int(b["y"] - r), int(b["x"] + r), int(b["y"] + r)], b


def main(vid, fi, c1, c2, track=None, out=None):
    cell = resolve(vid, int(fi), c1, c2)
    box, blob = snap(vid, int(fi), cell)
    print("cell %s/%s -> %s   box %s%s"
          % (c1.upper(), c2.upper(), cell, box,
             "" if blob is None else "  (blob area %d, contrast %.1f)"
             % (blob["area"], blob["contrast"])))
    rec = {"vid": str(vid), "frame": int(fi), "cells": [c1.upper(), c2.upper()],
           "cell_box": cell, "box": box,
           "blob": None if blob is None else {"area": blob["area"],
                                              "contrast": blob["contrast"]}}
    if track:
        lo, hi = [int(v) for v in track.split(",")]
        path = os.path.join(HERE, "videos", str(vid) + ".mp4")
        outp = out or os.path.join(HERE, "work", "move",
                                   "%s_f%d.json" % (vid, int(fi)))
        os.makedirs(os.path.dirname(outp), exist_ok=True)
        t = movemask.main(path, outp, int(fi), box, lo, hi,
                          "%s f%s" % (vid, fi))
        rec["track"] = outp if t else None
        rec["tracked"] = None if not t else [t["f0"], t["f1"], len(t["keyframes"])]
    dst = out or os.path.join(HERE, "work", "cellbox",
                              "%s_f%05d.json" % (vid, int(fi)))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(rec, open(dst, "w"), indent=1)
    print(dst)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    main(a[0], a[1], a[2], a[3], o.get("track"), o.get("out"))
