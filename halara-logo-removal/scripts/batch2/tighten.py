"""Find the mark inside a confirmed sighting, instead of trusting its box.

A verify agent answers two questions at once and only one of them was checked.
"Is there a mark" it answers well - it looks at a full-resolution crop and
describes the glyph correctly. "Where is it" it answers by reading coordinates
off a grid, and measuring those boxes against the picture showed about half are
unusable: the mark pinned to one edge, boxes 286 and 320 pixels wide for a
20-pixel glyph, and one box with no bright mark in it at all.

Painting from those gives a crater in clean footage, or a patch of fabric next
to an untouched logo. Handing one to the template tracker as a seed gives it a
patch of plain fabric, which is the lock-on failure the anchor and flatness
tests were added to stop.

So the box is demoted to a hint. The mark is located by looking for what it
actually is: a small, bright, compact blob on fabric. Size is the discriminating
constraint - every correctly-boxed example measured 21 to 99 pixels of bright
area, while the blobs that filled the over-wide boxes measured 423 to 2098 and
are skin, wall and highlight. A candidate outside that range is not the mark
however bright it is.

Nothing here is trusted either: every result is drawn for review by boxcheck.py
before a single frame is painted.

Usage: tighten.py ITEMS.json OUT.json
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zoomfr

A_MIN, A_MAX = 12, 260       # bright-pixel area of a printed mark, measured
ASPECT = 4.0
GROW = 3.0                   # search window, as a multiple of the hint box
WIN_MIN = 130
PADPX = 7                    # margin kept around the glyph in the tight box


def candidates(gray):
    """Every small bright compact blob, with its contrast against the surround."""
    out = []
    for mult in (2.2, 1.6, 1.1):
        thr = gray.mean() + mult * gray.std()
        n, lbl, st, cen = cv2.connectedComponentsWithStats((gray > thr).astype(np.uint8), 8)
        for k in range(1, n):
            a = int(st[k, cv2.CC_STAT_AREA])
            w, h = int(st[k, cv2.CC_STAT_WIDTH]), int(st[k, cv2.CC_STAT_HEIGHT])
            if not (A_MIN <= a <= A_MAX):
                continue
            if max(w, h) / max(1.0, min(w, h)) > ASPECT:
                continue
            if w < 4 or h < 4:
                continue
            m = (lbl == k)
            ring = cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8), 1).astype(bool) & ~m
            if ring.sum() < 10:
                continue
            out.append({"area": a, "cx": float(cen[k][0]), "cy": float(cen[k][1]),
                        "w": w, "h": h,
                        "contrast": float(gray[m].mean() - gray[ring].mean())})
    return out


def pick(cands, hint_cx, hint_cy, win_w, win_h):
    """Highest contrast, with a mild pull towards where the reviewer pointed."""
    best, bs = None, -1e9
    for c in cands:
        d = ((c["cx"] - hint_cx) ** 2 + (c["cy"] - hint_cy) ** 2) ** 0.5
        norm = d / max(1.0, (win_w ** 2 + win_h ** 2) ** 0.5 / 2)
        s = c["contrast"] - 28.0 * norm
        if s > bs:
            bs, best = s, c
    return best, bs


def main(inp, outp):
    items = json.load(open(inp))
    byvid = {}
    for it in items:
        byvid.setdefault(str(it["vid"]), []).append(it)
    out = []
    for vid, its in sorted(byvid.items()):
        path = os.path.join(HERE, "videos", vid + ".mp4")
        if not os.path.exists(path):
            print("  no source for %s" % vid); continue
        got, W, H = zoomfr.grab(path, {int(i["frame"]) for i in its})
        for it in its:
            f = got.get(int(it["frame"]))
            rec = dict(it)
            if f is None:
                rec.update(found=False, why="frame not decoded")
                out.append(rec); continue
            x0, y0, x1, y1 = [int(v) for v in it["box"]]
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            side = max(x1 - x0, y1 - y0, 20)
            half = max(WIN_MIN, side * GROW) / 2.0
            wx0, wy0 = int(max(0, cx - half)), int(max(0, cy - half))
            wx1, wy1 = int(min(W, cx + half)), int(min(H, cy + half))
            sub = f[wy0:wy1, wx0:wx1]
            if sub.size == 0:
                rec.update(found=False, why="window outside the frame")
                out.append(rec); continue
            g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
            cands = candidates(g)
            best, score = pick(cands, cx - wx0, cy - wy0, wx1 - wx0, wy1 - wy0)
            if best is None:
                rec.update(found=False, why="no blob of mark size in the search window",
                           window=[wx0, wy0, wx1, wy1])
                out.append(rec); continue
            r = max(best["w"], best["h"]) / 2.0 + PADPX
            tb = [int(wx0 + best["cx"] - r), int(wy0 + best["cy"] - r),
                  int(wx0 + best["cx"] + r), int(wy0 + best["cy"] + r)]
            moved = ((tb[0] + tb[2]) / 2 - cx) ** 2 + ((tb[1] + tb[3]) / 2 - cy) ** 2
            rec.update(found=True, tight=tb, area=best["area"],
                       contrast=round(best["contrast"], 1),
                       moved=round(moved ** 0.5, 1), score=round(score, 1),
                       window=[wx0, wy0, wx1, wy1])
            out.append(rec)
            print("  %-16s %3dx%-3d -> %dx%d  area %3d  contrast %5.1f  moved %5.1fpx"
                  % (it.get("label", vid), x1 - x0, y1 - y0, tb[2] - tb[0], tb[3] - tb[1],
                     best["area"], best["contrast"], moved ** 0.5))
    json.dump(out, open(outp, "w"), indent=1)
    found = [o for o in out if o.get("found")]
    far = [o for o in found if o["moved"] > 40]
    print("\n%d sighting(s): %d located, %d not found, %d moved more than 40px"
          % (len(out), len(found), len(out) - len(found), len(far)))
    for o in out:
        if not o.get("found"):
            print("  NOT FOUND  %s: %s" % (o.get("label"), o.get("why")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
