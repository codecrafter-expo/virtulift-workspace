"""Calibration card for the WIDE band, built from a confirmed LARGE mark.

The wide band cannot show a 20px garment glyph - refband.py measured it at
~10px and the card proves it unreadable. Calibrating that band against the
garment glyph would therefore teach a reviewer the wrong lesson: that nothing
is findable here. What the band is actually for is the large stuff, so it is
calibrated against a large confirmed mark instead - the green Halara packaging
held to camera in rank 41, tracked and verified by eye in work/move.

Usage: refwide.py [out.png]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep2, bands

REF = "7573113474851589390"          # rank 41
TRACK = os.path.join(HERE, "work", "move", "r41_final.json")
NPICK = 6


def main(out=None):
    out = out or os.path.join(HERE, "work", "refwide.png")
    ks = json.load(open(TRACK))["keyframes"]
    ks = sorted(ks, key=lambda q: q["f"])
    step = max(1, len(ks) // NPICK)
    pick = {k["f"]: k["box"] for k in ks[::step][:NPICK]}
    path = os.path.join(HERE, "videos", REF + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n, got, i = w * h * 3, {}, 0
    while i <= max(pick):
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in pick:
            got[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()

    tw, th = bands.WIDE_W - 2, bands.WIDE_H - 2
    cols, ks_, sizes = [], [], []
    for fi in sorted(got):
        clean, k = gsweep2.fit(got[fi], tw, th)
        ks_.append(k)
        ox = (tw - int(w * k)) // 2
        oy = (th - int(h * k)) // 2
        bx = pick[fi]
        sizes.append(max(bx[2] - bx[0], bx[3] - bx[1]))
        ring = clean.copy()
        cv2.rectangle(ring, (int(bx[0] * k) + ox - 3, int(bx[1] * k) + oy - 3),
                      (int(bx[2] * k) + ox + 3, int(bx[3] * k) + oy + 3), (0, 230, 255), 2)
        lab = np.full((20, tw, 3), 18, np.uint8)
        cv2.putText(lab, "f%d  (%dpx object -> %dpx here)"
                    % (fi, sizes[-1], int(sizes[-1] * k)), (4, 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (60, 255, 255), 1)
        cols.append(np.vstack([lab, clean, np.full((8, tw, 3), 18, np.uint8), ring]))
    if not cols:
        print("no tiles"); return
    rows = []
    for s in range(0, len(cols), 3):
        grp = cols[s:s + 3]
        rows.append(np.hstack([np.hstack([c, np.full((c.shape[0], 8, 3), 18, np.uint8)])
                               for c in grp]))
    wid = max(r.shape[1] for r in rows)
    rows = [np.hstack([r, np.full((r.shape[0], wid - r.shape[1], 3), 18, np.uint8)])
            if r.shape[1] < wid else r for r in rows]
    body = np.vstack([np.vstack([r, np.full((10, wid, 3), 18, np.uint8)]) for r in rows])
    mk = float(np.median(ks_))
    head = np.full((80, wid, 3), 18, np.uint8)
    for j, (txt, col) in enumerate([
            ("CONFIRMED Halara PACKAGING through the WIDE band: %.2fx." % mk, (255, 255, 255)),
            ("This is the size of thing the wide band is for. A 20px garment glyph",
             (190, 220, 255)),
            ("reads at ~%.0fpx here and is NOT findable - do not hunt for it." % (20 * mk),
             (150, 190, 255)),
            ("upper tile: as your pages render it. lower tile: true position boxed.",
             (190, 220, 255))]):
        cv2.putText(head, txt, (8, 18 + j * 17), cv2.FONT_HERSHEY_SIMPLEX, 0.44, col, 1)
    cv2.imwrite(out, np.vstack([head, body]))
    print("wide object card: %.2fx, objects %d-%dpx -> %d-%dpx on the page\n%s"
          % (mk, min(sizes), max(sizes), int(min(sizes) * mk), int(max(sizes) * mk), out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
