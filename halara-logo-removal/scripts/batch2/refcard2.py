"""Calibration card at the scale the review actually uses.

Same idea as the first card and the same confirmed example - rank 14 of batch
one, frames 205-235 - but rendered through the sweep the reviewers will read,
so what they see here is exactly what a real mark looks like on their pages.

The first card was itself the evidence that the first sweep was too small: in
its unringed row the mark is a speck. Keeping both is the point. This one has
to show a glyph.

Usage: refcard2.py [out.png]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep, gsweep2

REF = "7571281505339706654"
PICK = [216, 220, 224, 228, 232, 236]
TW, TH = gsweep2.TILE_W - 2, gsweep2.TILE_H - 2


def main(out=None):
    out = out or os.path.join(HERE, "work", "refcard2.png")
    paint = json.load(open(os.path.join(HERE, "work", "paint14.json")))
    path = os.path.join(HERE, "videos", REF + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    got, i = {}, 0
    while i <= max(PICK):
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in PICK:
            got[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()

    cols = []
    for fi in PICK:
        if fi not in got:
            continue
        f = got[fi]
        r = gsweep.roi(f)
        if r is None:
            continue
        x0, y0, x1, y1 = r
        dx, dy = int((x1 - x0) * gsweep2.PAD), int((y1 - y0) * gsweep2.PAD)
        x0, y0 = max(0, x0 - dx), max(0, y0 - dy)
        x1, y1 = min(w, x1 + dx), min(h, y1 + dy)
        clean, k = gsweep2.fit(f[y0:y1, x0:x1], TW, TH)
        ox = (TW - int((x1 - x0) * k)) // 2
        oy = (TH - int((y1 - y0) * k)) // 2
        ring = clean.copy()
        # nearest painted frame, the list is per-frame and PICK may fall between
        key = min(paint, key=lambda s: abs(int(s) - fi))
        if abs(int(key) - fi) <= 2:
            for sp in paint[key]:
                cx = int((sp["x"] - x0) * k) + ox
                cy = int((sp["y"] - y0) * k) + oy
                cv2.circle(ring, (cx, cy), int(sp["r"] * k) + 8, (0, 230, 255), 2)
        lab = np.full((20, TW, 3), 18, np.uint8)
        cv2.putText(lab, "f%d" % fi, (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (60, 255, 255), 1)
        cols.append(np.vstack([lab, clean, np.full((8, TW, 3), 18, np.uint8), ring]))
    if not cols:
        print("no tiles"); return None
    # three to a row, the card is for reading not for scrolling
    rows = []
    for s in range(0, len(cols), 3):
        grp = cols[s:s + 3]
        rows.append(np.hstack([np.hstack([c, np.full((c.shape[0], 8, 3), 18, np.uint8)])
                               for c in grp]))
    wid = max(r.shape[1] for r in rows)
    rows = [np.hstack([r, np.full((r.shape[0], wid - r.shape[1], 3), 18, np.uint8)])
            if r.shape[1] < wid else r for r in rows]
    body = np.vstack([np.vstack([r, np.full((10, wid, 3), 18, np.uint8)]) for r in rows])
    head = np.full((62, wid, 3), 18, np.uint8)
    for j, (txt, col) in enumerate([
            ("CONFIRMED Halara garment mark, at review scale.", (255, 255, 255)),
            ("upper tile of each pair: exactly as your pages render it.", (190, 220, 255)),
            ("lower tile: the same frame, true position ringed.", (190, 220, 255))]):
        cv2.putText(head, txt, (8, 20 + j * 18), cv2.FONT_HERSHEY_SIMPLEX, 0.46, col, 1)
    cv2.imwrite(out, np.vstack([head, body]))
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
