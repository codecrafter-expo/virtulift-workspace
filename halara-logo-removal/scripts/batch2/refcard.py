"""A calibration card: what the garment mark actually looks like at sweep scale.

Reviewers are about to judge 400-odd pages of 132px tiles. Told only to "find
the Halara logo" they will either flag every seam highlight or, worse, pass over
the real thing - at this scale the mark is a few bright strokes, not a readable
word, and it is easy to dismiss as a fabric glint.

So show them the one example that is confirmed: rank 14 of the first batch,
frames 205-235, hand-verified and already painted out of the delivery. The top
row is the tile exactly as the sweep renders it, with nothing drawn on it. The
bottom row is the same tile with the known position ringed.

The order matters. If only the ringed version were shown, a reviewer would learn
to look for rings. Seeing the clean tile first is the actual task, and the ring
below is the answer to check against.

Usage: refcard.py [out.png]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep

REF_VID = "7571281505339706654"          # batch 1 rank 14
PAINT = os.path.join(HERE, "work", "paint14.json")
TILE = gsweep.TILE
PICK = [207, 213, 219, 225, 229, 233]    # spread across the 31 frames it is up


def main(out=None):
    out = out or os.path.join(HERE, "work", "refcard.png")
    paint = json.load(open(PAINT))
    path = os.path.join(HERE, "videos", REF_VID + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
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
        if fi not in got or str(fi) not in paint:
            continue
        f = got[fi]
        r = gsweep.roi(f)
        if r is None:
            continue
        x0, y0, x1, y1 = r
        k = (TILE - 2) / float(x1 - x0), (TILE - 2) / float(y1 - y0)
        clean = cv2.resize(f[y0:y1, x0:x1], (TILE - 2, TILE - 2),
                           interpolation=cv2.INTER_CUBIC)
        ring = clean.copy()
        for sp in paint[str(fi)]:
            cx = int((sp["x"] - x0) * k[0])
            cy = int((sp["y"] - y0) * k[1])
            cv2.circle(ring, (cx, cy), int(sp["r"] * k[0]) + 5, (0, 230, 255), 1)
        lab = np.full((16, TILE - 2, 3), 18, np.uint8)
        cv2.putText(lab, "f%d" % fi, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38,
                    (60, 255, 255), 1)
        cols.append(np.vstack([lab, clean, np.full((6, TILE - 2, 3), 18, np.uint8), ring]))
    if not cols:
        print("no reference tiles built")
        return None
    body = np.hstack([np.hstack([c, np.full((c.shape[0], 6, 3), 18, np.uint8)])
                      for c in cols])
    head = np.full((46, body.shape[1], 3), 18, np.uint8)
    cv2.putText(head, "CONFIRMED garment mark, sweep scale. top: tile as rendered.",
                (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (255, 255, 255), 1)
    cv2.putText(head, "bottom: same tile, known position ringed.",
                (6, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (160, 220, 255), 1)
    cv2.imwrite(out, np.vstack([head, body]))
    print(out)
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
