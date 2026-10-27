"""Calibration cards for the torso and wide bands, at those bands' own scale.

The garment band got measured against the one confirmed mark before anyone
reviewed it, and failed that measurement. The two new bands get the same test
rather than the benefit of the doubt: the same mark - rank 14 of batch one,
frames 216-236, boxes in work/paint14.json - rendered through each band's own
tile geometry, so the card shows exactly what a reviewer of that band is up
against.

It also prints whether the mark's true position even lands inside the band's
crop. 'Not in the crop' is a real answer and a useful one: the torso band is
shoulders-to-hip and this mark is on a waistband, so if it falls outside, that
is the band's honest limit and the garment band is what covers it.

Usage: refband.py BAND [out.png]      BAND = torso | wide
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep2, bands

REF = "7571281505339706654"
PICK = [216, 220, 224, 228, 232, 236]


def geom(band):
    if band == "wide":
        return bands.WIDE_W - 2, bands.WIDE_H - 2
    return bands.TILE_W - 2, bands.TILE_H - 2


def crop(band, f):
    """The band's own region for this frame, as bands.py computes it."""
    h, w = f.shape[:2]
    if band == "wide":
        return 0, 0, w, h
    r = bands.torso_roi(f)
    if r is None:
        return None
    x0, y0, x1, y1 = r
    dx, dy = int((x1 - x0) * bands.PAD), int((y1 - y0) * bands.PAD)
    return (max(0, x0 - dx), max(0, y0 - dy), min(w, x1 + dx), min(h, y1 + dy))


def main(band, out=None):
    out = out or os.path.join(HERE, "work", "refband_%s.png" % band)
    paint = json.load(open(os.path.join(HERE, "work", "paint14.json")))
    path = os.path.join(HERE, "videos", REF + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n, got, i = w * h * 3, {}, 0
    while i <= max(PICK):
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in PICK:
            got[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()

    tw, th = geom(band)
    cols, inside, outside, ks = [], 0, 0, []
    for fi in PICK:
        if fi not in got:
            continue
        f = got[fi]
        c = crop(band, f)
        if c is None:
            print("f%d: no pose, band produces no tile" % fi)
            continue
        x0, y0, x1, y1 = c
        clean, k = gsweep2.fit(f[y0:y1, x0:x1], tw, th)
        ks.append(k)
        ox = (tw - int((x1 - x0) * k)) // 2
        oy = (th - int((y1 - y0) * k)) // 2
        ring = clean.copy()
        key = min(paint, key=lambda s: abs(int(s) - fi))
        hit = False
        if abs(int(key) - fi) <= 2:
            for sp in paint[key]:
                cx = int((sp["x"] - x0) * k) + ox
                cy = int((sp["y"] - y0) * k) + oy
                if 0 <= cx < tw and 0 <= cy < th:
                    hit = True
                    cv2.circle(ring, (cx, cy), int(sp["r"] * k) + 8, (0, 230, 255), 2)
        inside += hit; outside += (not hit)
        lab = np.full((20, tw, 3), 18, np.uint8)
        cv2.putText(lab, "f%d %s" % (fi, "" if hit else "(mark NOT in this crop)"),
                    (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    (60, 255, 255) if hit else (120, 120, 255), 1)
        cols.append(np.vstack([lab, clean, np.full((8, tw, 3), 18, np.uint8), ring]))
    if not cols:
        print("no tiles for band %s" % band); return None
    rows = []
    for s in range(0, len(cols), 3):
        grp = cols[s:s + 3]
        rows.append(np.hstack([np.hstack([c, np.full((c.shape[0], 8, 3), 18, np.uint8)])
                               for c in grp]))
    wid = max(r.shape[1] for r in rows)
    rows = [np.hstack([r, np.full((r.shape[0], wid - r.shape[1], 3), 18, np.uint8)])
            if r.shape[1] < wid else r for r in rows]
    body = np.vstack([np.vstack([r, np.full((10, wid, 3), 18, np.uint8)]) for r in rows])
    mk = float(np.median(ks)) if ks else 0.0
    head = np.full((62, wid, 3), 18, np.uint8)
    for j, (txt, col) in enumerate([
            ("CONFIRMED Halara garment mark through the %s band: %.2fx, a 20px mark at ~%.0fpx."
             % (band.upper(), mk, 20 * mk), (255, 255, 255)),
            ("upper tile of each pair: exactly as your %s pages render it." % band,
             (190, 220, 255)),
            ("lower tile: the same frame, true position ringed.", (190, 220, 255))]):
        cv2.putText(head, txt, (8, 20 + j * 18), cv2.FONT_HERSHEY_SIMPLEX, 0.46, col, 1)
    cv2.imwrite(out, np.vstack([head, body]))
    print("%s: median %.2fx (a 20px mark reads at ~%.0fpx); mark inside the crop on "
          "%d of %d frames\n%s" % (band, mk, 20 * mk, inside, inside + outside, out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
