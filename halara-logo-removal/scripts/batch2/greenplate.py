"""Cover a Halara packaging plate by its colour, not by reading its logo.

Two marks in this batch are printed on the same saturated green packaging, and
both defeat template tracking for the same reason: the card is hand-held, so it
swings towards and away from the camera and the logo spends a good part of its
time motion-blurred. The tracker drops exactly those frames - and a blurred
'Halara' is still a legible 'Halara'.

The card's colour does not blur away. So segment the plate instead: a green this
saturated is not otherwise in these shots, the largest such region is the card,
and its bounding box contains the logo wherever on the card the logo happens to
be. Painting the whole face is free here because the face is flat green; there
is nothing to preserve inside it.

What this will not do is find the card when it is edge-on or out of shot, and
those frames show no logo either, so the box is simply not emitted.

Usage: greenplate.py VIDEO OUT.json F_LO F_HI [label]
"""
import os, sys, json, subprocess
import numpy as np, cv2

H_LO, H_HI = 58, 88           # measured on the card; the teal top in #41 sits at 93-99
S_MIN = 40
V_LO, V_HI = 55, 235
MIN_AREA = 900
EVERY = 2
PAD = 4
_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))


def plate(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (H_LO, S_MIN, V_LO), (H_HI, 255, V_HI))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _K, iterations=2)
    nl, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    best, area = None, 0
    for i in range(1, nl):
        a = stats[i, cv2.CC_STAT_AREA]
        if a > area:
            area, best = a, i
    if best is None or area < MIN_AREA:
        return None, area
    x = stats[best, cv2.CC_STAT_LEFT]; y = stats[best, cv2.CC_STAT_TOP]
    w = stats[best, cv2.CC_STAT_WIDTH]; h = stats[best, cv2.CC_STAT_HEIGHT]
    return [int(x), int(y), int(x + w), int(y + h)], int(area)


def main(path, outp, lo, hi, label=""):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,nb_frames", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    N = int(pr[2]) if len(pr) > 2 and pr[2].isdigit() else 0
    hi = min(hi, (N - 1) if N else hi)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 8)
    n = w * h * 3
    boxes, i = {}, 0
    while i <= hi:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if lo <= i <= hi:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            bx, _ = plate(f)
            if bx:
                boxes[i] = bx
        i += 1
    dec.stdout.close(); dec.kill()
    if not boxes:
        print("no plate found in f%d-%d" % (lo, hi))
        return None
    fs = sorted(boxes)
    keys = [f for f in fs if (f - fs[0]) % EVERY == 0]
    if fs[-1] not in keys:
        keys.append(fs[-1])
    kf = [{"f": f, "box": [max(0, boxes[f][0] - PAD), max(0, boxes[f][1] - PAD),
                           min(w, boxes[f][2] + PAD), min(h, boxes[f][3] + PAD)]}
          for f in keys]
    rec = {"mode": "inpaint", "keyframes": kf, "hold": 2, "f0": fs[0], "f1": fs[-1],
           "label": label, "found_frames": len(fs), "span": fs[-1] - fs[0] + 1,
           "why": "Halara packaging covered by the plate's colour; the logo blurs with "
                  "the hand but the green does not, so this holds on the frames a "
                  "template tracker drops"}
    json.dump(rec, open(outp, "w"), indent=1)
    print("%s: plate in %d of %d frames f%d-%d, %d keyframes -> %s"
          % (label or os.path.basename(path), len(fs), fs[-1] - fs[0] + 1,
             fs[0], fs[-1], len(kf), outp))
    return rec


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]),
         sys.argv[5] if len(sys.argv) > 5 else "")
