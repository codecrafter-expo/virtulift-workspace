"""Grow each caption mask until the brand is actually gone, measured not eyeballed.

Reading a box off a zoomed screenshot is guesswork, and the guess was wrong
twice: the first box for #22 cut into the "ON" before the brand and clipped the
final A, and #34's clipped its last letter. A clipped mask leaves a legible
stub, which is the same failure as leaving the word.

So the box is not judged by eye. It is applied to real frames, the result is
read back, and it is accepted only when the reader can no longer find the brand
anywhere in the line. If a stub survives the box grows and the test runs again.

Growth is sideways first, because the error is nearly always horizontal - a
proportional face makes the character-position estimate drift along the line,
not across it.

Usage: maskfit.py WORDBOX.json OUT.json
"""
import os, sys, json, re, subprocess
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos")
ocr = RapidOCR()
BRAND = re.compile(r"h[i1l]?[ao]l?ara|halar|alara|hilara|alar", re.I)
STUB = re.compile(r"hala|alar|lara|hal[ao]", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def frames_of(path, want):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    got, i, last = {}, 0, max(want)
    while i <= last:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in want:
            got[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()
    return got, w, h


def inpaint(frame, box):
    out = frame.copy()
    x0, y0, x1, y1 = [int(v) for v in box]
    m = np.zeros(frame.shape[:2], np.uint8)
    m[max(0, y0):y1, max(0, x0):x1] = 255
    return cv2.inpaint(out, m, 7, cv2.INPAINT_TELEA)


def residue(frame, line, box):
    """Read the line back after masking. Returns the offending text, or ''."""
    f = inpaint(frame, box)
    x0, y0, x1, y1 = [int(v) for v in line]
    pad = 10
    crop = f[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
    if crop.size == 0:
        return ""
    got, _ = ocr(cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
    for _, txt, _ in (got or []):
        t = norm(txt)
        if BRAND.search(t) or STUB.search(t):
            return txt
    return ""


def main(inp, outp):
    src = json.load(open(inp))
    out = {}
    for vid, lst in src.items():
        path = os.path.join(VID, vid + ".mp4")
        fixed = []
        for m in lst:
            lo, hi = m["f0"], m["f1"]
            samp = sorted({int(lo + k * (hi - lo) / 5) for k in range(6)})
            frames, w, h = frames_of(path, set(samp))
            box = list(m["box"])
            line = m["line"]
            grow, bad = 0, None
            for it in range(14):
                bad = None
                for f in samp:
                    if f not in frames:
                        continue
                    r = residue(frames[f], line, box)
                    if r:
                        bad = (f, r)
                        break
                if bad is None:
                    break
                # widen sideways within the line, then a little vertically
                box[0] = max(line[0] - 6, box[0] - 9)
                box[2] = min(line[2] + 6, box[2] + 9)
                if it >= 6:
                    box[1] -= 3
                    box[3] += 3
                grow += 1
            m2 = dict(m)
            m2["box"] = [int(v) for v in box]
            m2["grew"] = grow
            m2["clean"] = bad is None
            if bad is not None:
                m2["residue"] = "f%d %r" % bad
            fixed.append(m2)
            print("  %s  %s -> %s  grew %d  %s"
                  % (vid, m["box"], m2["box"], grow,
                     "CLEAN" if bad is None else "STILL READS %r @f%d" % (bad[1], bad[0])),
                  flush=True)
        out[vid] = fixed
    json.dump(out, open(outp, "w"), indent=1)
    print("wrote %s" % outp)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
