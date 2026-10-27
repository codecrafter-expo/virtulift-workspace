"""Ask where the mark is in a way that cannot be read wrong: name a labelled cell.

Reading a box off a coordinate grid is arithmetic done by eye, and it is where
the verify pass broke. The agents saw the glyph and described it correctly, then
returned boxes that measurement showed were wrong about half the time - pinned
to an edge, 286 and 320 pixels wide for a 20-pixel mark, one with no bright mark
inside it at all.

Naming a cell is not arithmetic. The region is drawn as a lettered-and-numbered
lattice, the answer is one label such as "D3", and this file turns that label
back into pixels. The conversion is code, so it cannot be off by a factor or an
origin.

Two passes get it tight: a coarse lattice over the whole pose region, then the
chosen cell redrawn with its own lattice. After two passes the cell is small
enough that a blob search inside it has nothing else to find.

The second pass is addressed by label too, not by numbers: --cell=F2 reads the
box out of the first pass JSON and redraws it. Nothing numeric passes through
whoever is reading the picture, which is the whole point.

Usage:
  cellzoom.py VID FRAME [--band=garment|torso|full] [--cell=F2]
                        [--box=x0,y0,x1,y1] [--out=path]
It writes a PNG and a JSON beside it; the JSON maps every cell label to its box
in frame coordinates.
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep, zoomfr

COLS, ROWS = 8, 6
TARGET = 980
LETTERS = "ABCDEFGH"


def region(band, frame):
    h, w = frame.shape[:2]
    if band == "full":
        return (0, 0, w, h)
    if band == "torso":
        import bands
        r = bands.torso_roi(frame)
    else:
        r = gsweep.roi(frame)
    if r is None:
        return (0, h // 3, w, h)
    x0, y0, x1, y1 = r
    dx, dy = int((x1 - x0) * 0.14), int((y1 - y0) * 0.14)
    return (max(0, x0 - dx), max(0, y0 - dy), min(w, x1 + dx), min(h, y1 + dy))


def draw(frame, box, fi, out):
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = frame[y0:y1, x0:x1]
    if sub.size == 0:
        return None
    k = max(1.0, TARGET / float(x1 - x0))
    big = cv2.resize(sub, (int((x1 - x0) * k), int((y1 - y0) * k)),
                     interpolation=cv2.INTER_CUBIC)
    H, W = big.shape[:2]
    cw, ch = W / float(COLS), H / float(ROWS)
    cells = {}
    for c in range(COLS):
        for r in range(ROWS):
            lab = "%s%d" % (LETTERS[c], r + 1)
            cells[lab] = [int(x0 + c * cw / k), int(y0 + r * ch / k),
                          int(x0 + (c + 1) * cw / k), int(y0 + (r + 1) * ch / k)]
            px, py = int(c * cw), int(r * ch)
            cv2.putText(big, lab, (px + 5, py + 19), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (0, 0, 0), 4)
            cv2.putText(big, lab, (px + 5, py + 19), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (0, 235, 255), 1)
    for c in range(1, COLS):
        cv2.line(big, (int(c * cw), 0), (int(c * cw), H), (0, 200, 220), 1)
    for r in range(1, ROWS):
        cv2.line(big, (0, int(r * ch)), (W, int(r * ch)), (0, 200, 220), 1)
    bar = np.full((26, W, 3), 18, np.uint8)
    cv2.putText(bar, "frame %d   region x %d-%d  y %d-%d   each cell is %dx%d source px"
                % (fi, x0, x1, y0, y1, int(cw / k), int(ch / k)), (6, 18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    img = np.vstack([bar, big])
    cv2.imwrite(out, img)
    json.dump({"vid_frame": fi, "region": [x0, y0, x1, y1], "cells": cells,
               "cell_px": [int(cw / k), int(ch / k)]},
              open(os.path.splitext(out)[0] + ".json", "w"), indent=1)
    return cells


def main(vid, fi, band="garment", box=None, out=None, path=None, cell=None):
    path = path or os.path.join(HERE, "videos", str(vid) + ".mp4")
    stem = os.path.join(HERE, "work", "cellzoom", "%s_f%05d" % (vid, fi))
    if cell:
        prev = stem + ".json"
        if not os.path.exists(prev):
            print("no first pass for %s frame %s - run it without --cell first"
                  % (vid, fi))
            return
        cells = json.load(open(prev))["cells"]
        key = cell.strip().upper()
        if key not in cells:
            print("no cell %r; labels run A1 to %s%d" % (key, LETTERS[COLS - 1], ROWS))
            return
        # a margin, because a mark on a cell boundary belongs to both
        bx = cells[key]
        mx, my = (bx[2] - bx[0]) // 4, (bx[3] - bx[1]) // 4
        box = [bx[0] - mx, bx[1] - my, bx[2] + mx, bx[3] + my]
        out = out or (stem + "_" + key + ".png")
    out = out or (stem + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    got, w, h = zoomfr.grab(path, {int(fi)})
    f = got.get(int(fi))
    if f is None:
        print("frame %s not decoded" % fi)
        return
    r = box or region(band, f)
    if draw(f, r, int(fi), out) is None:
        print("empty region")
        return
    print(out)
    print(os.path.splitext(out)[0] + ".json")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    bx = [int(v) for v in opt["box"].split(",")] if opt.get("box") else None
    main(args[0], int(args[1]), opt.get("band", "garment"), bx,
         opt.get("out"), opt.get("path"), opt.get("cell"))
