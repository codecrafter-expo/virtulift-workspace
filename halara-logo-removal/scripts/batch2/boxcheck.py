"""Look at the boxes a verify pass returned, before anything is painted from them.

A verdict of "real" is about whether a mark is there. The box is a separate
claim - where it is and how big - and nothing has checked it. The sizes coming
back are bimodal: most are 16-65px across, which fits a 20px glyph with a
margin, and a handful are 86-320px, which on a 720-wide frame is half the
picture. Painted, one of those is a crater; handed to the template tracker as a
seed it is a patch of plain fabric, which is exactly the lock-on failure the
anchor and flatness tests were added to stop.

So each box gets drawn on its own frame, beside its own contents enlarged, and
is looked at.

With --each it writes one image per sighting instead of contact sheets, so each
can be judged on its own. That split matters: reading coordinates off a grid is
where the verify agents went wrong, and a yes/no about a picture asks nothing of
them but their eyes.

Usage: boxcheck.py ITEMS.json [out_prefix] [--each]
  ITEMS.json: [{"vid":..., "frame":..., "box":[x0,y0,x1,y1], "label":...}, ...]
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zoomfr

CELL_H = 190
PAD = 1.8          # context around the box, as a multiple of its longer side
PER = 6


def row(frame, box, label):
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in box]
    side = max(x1 - x0, y1 - y0, 8)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    half = int(side * PAD / 2)
    ctx = (max(0, cx - half), max(0, cy - half), min(w, cx + half), min(h, cy + half))
    sub = frame[ctx[1]:ctx[3], ctx[0]:ctx[2]].copy()
    if sub.size == 0:
        return None
    k = CELL_H / float(sub.shape[0])
    sub = cv2.resize(sub, (max(1, int(sub.shape[1] * k)), CELL_H), interpolation=cv2.INTER_NEAREST)
    cv2.rectangle(sub, (int((x0 - ctx[0]) * k), int((y0 - ctx[1]) * k)),
                  (int((x1 - ctx[0]) * k), int((y1 - ctx[1]) * k)), (0, 230, 255), 1)

    inner = frame[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    if inner.size == 0:
        inner = np.full((8, 8, 3), 40, np.uint8)
    k2 = CELL_H / float(inner.shape[0])
    inner = cv2.resize(inner, (max(1, int(inner.shape[1] * k2)), CELL_H),
                       interpolation=cv2.INTER_NEAREST)

    gap = np.full((CELL_H, 6, 3), 18, np.uint8)
    body = np.hstack([sub, gap, inner])
    bar = np.full((22, body.shape[1], 3), 18, np.uint8)
    cv2.putText(bar, "%s  %dx%dpx" % (label, x1 - x0, y1 - y0), (4, 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (60, 255, 255), 1)
    return np.vstack([bar, body])


def main(inp, prefix=None, each=False):
    prefix = prefix or os.path.join(HERE, "work", "boxcheck")
    items = json.load(open(inp))
    byvid = {}
    for it in items:
        byvid.setdefault(str(it["vid"]), []).append(it)
    cells = []
    for vid, its in sorted(byvid.items()):
        path = os.path.join(HERE, "videos", vid + ".mp4")
        if not os.path.exists(path):
            print("  no source for", vid); continue
        want = sorted({int(i["frame"]) for i in its})
        got, w, h = zoomfr.grab(path, set(want))
        for it in its:
            f = got.get(int(it["frame"]))
            if f is None:
                print("  %s f%s not decoded" % (vid, it["frame"])); continue
            c = row(f, it["box"], it.get("label", vid))
            if c is None:
                continue
            if each:
                dst = "%s_%s.png" % (prefix, it.get("key") or ("%s_f%s" % (vid, it["frame"])))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                cv2.imwrite(dst, c)
                print(dst)
            else:
                cells.append(c)
    if each:
        return
    if not cells:
        print("nothing to draw"); return
    made = []
    for s in range(0, len(cells), PER):
        grp = cells[s:s + PER]
        wid = max(c.shape[1] for c in grp)
        grp = [np.hstack([c, np.full((c.shape[0], wid - c.shape[1], 3), 18, np.uint8)])
               if c.shape[1] < wid else c for c in grp]
        img = np.vstack([np.vstack([c, np.full((8, wid, 3), 18, np.uint8)]) for c in grp])
        dst = "%s_p%02d.png" % (prefix, s // PER)
        cv2.imwrite(dst, img)
        made.append(dst)
    for p in made:
        print(p)
    return made


if __name__ == "__main__":
    argv = [a for a in sys.argv[1:] if a != "--each"]
    main(argv[0], argv[1] if len(argv) > 1 else None, "--each" in sys.argv)
