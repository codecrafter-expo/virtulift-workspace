"""Find the brand WORD inside a caption line, and the exact frames it is up.

The sweep reports line boxes - "sis when Halara leggings" as one rectangle -
and covering the whole line would take the creator's sentence with it. Covering
only the brand leaves "sis when ___ leggings", which reads as a redaction
rather than as damage.

Getting a word box out of a line needs the line cropped and re-read at 3x,
where the reader splits words it glued together at video scale; 'ONHALARA
TUMMY' is really "ON HALARA TUMMY" and the brand is only the middle of it.
Where even the zoomed read keeps the word glued, the box is apportioned by
character position, which is approximate for a proportional face and so is
padded.

Frame edges matter too: the sweep sampled every 10th frame, so a caption
reported at 0-160 really ends somewhere in 160-169. Each edge is walked one
frame at a time.

Usage: wordbox.py OUT.json
"""
import os, sys, json, re, subprocess
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos")
W = os.path.join(HERE, "work")
ocr = RapidOCR()
BRAND = re.compile(r"h[i1l]?[ao]l?ara|halar|alara|hilara", re.I)

# vid -> list of (line_box, f_lo_hint, f_hi_hint, orient)
JOBS = {
    "7572387961954749727": [([153, 581, 567, 620], 0, 169, "nor")],      # 22
    "7636036148225264910": [([91, 131, 631, 187], 0, 981, "nor")],       # 23
    "7525637488191229215": [([201, 688, 377, 732], 0, 89, "nor")],       # 24
    "7575659858871979295": [([165, 372, 412, 403], 0, 869, "nor")],      # 34
    "7573113474851589390": [([131, 726, 586, 767], 0, 247, "nor")],      # 41
    "7602633126048828685": [([139, 809, 568, 883], 0, 99, "nor")],       # 54
}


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


def word_in_line(frame, box, zoom=3):
    """Return the brand word's box in frame coords, or None."""
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = 6
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1 = min(frame.shape[1], x1 + pad); y1 = min(frame.shape[0], y1 + pad)
    crop = frame[y0:y1, x0:x1]
    if crop.size == 0:
        return None
    big = cv2.resize(crop, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    got, _ = ocr(big)
    best = None
    for b, txt, conf in (got or []):
        t = norm(txt)
        if not BRAND.search(t):
            continue
        xs = [q[0] for q in b]; ys = [q[1] for q in b]
        bx0, bx1 = min(xs) / zoom + x0, max(xs) / zoom + x0
        by0, by1 = min(ys) / zoom + y0, max(ys) / zoom + y0
        m = BRAND.search(t)
        if len(t) > len(m.group(0)) + 1:
            # still glued: apportion by character position, then pad
            frac0 = m.start() / len(t)
            frac1 = m.end() / len(t)
            wdt = bx1 - bx0
            nx0 = bx0 + wdt * frac0 - 4
            nx1 = bx0 + wdt * frac1 + 4
            bx0, bx1 = nx0, nx1
        cand = [int(bx0), int(by0), int(bx1), int(by1)]
        if best is None or (cand[2] - cand[0]) < (best[2] - best[0]):
            best = cand
    return best


def line_present(frame, box):
    x0, y0, x1, y1 = [int(v) for v in box]
    crop = frame[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4]
    if crop.size == 0:
        return False
    got, _ = ocr(cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
    return any(BRAND.search(norm(t)) for _, t, _ in (got or []))


def main(outp):
    res = {}
    for vid, jobs in JOBS.items():
        path = os.path.join(VID, vid + ".mp4")
        out = []
        for box, lo, hi in [(j[0], j[1], j[2]) for j in jobs]:
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                    "-show_entries", "stream=nb_frames", "-of", "csv=p=0", path],
                                   capture_output=True, text=True).stdout.strip()
            N = int(probe or 0)
            hi = min(hi, N - 1)
            # word box from several frames spread through the range
            samp = sorted({int(lo + k * (hi - lo) / 6) for k in range(7)})
            edge = sorted({max(0, lo - 2), lo, lo + 1} |
                          set(range(max(0, hi - 12), min(N, hi + 14))))
            frames, w, h = frames_of(path, set(samp) | set(edge))
            boxes = [b for f in samp if (b := word_in_line(frames[f], box)) if f in frames]
            if not boxes:
                print("  %s: no word box found in line %s" % (vid, box))
                continue
            B = np.median(np.array(boxes), axis=0).astype(int)
            # walk the trailing edge one frame at a time
            end = hi
            for f in sorted(x for x in edge if x >= hi - 12):
                if f in frames and line_present(frames[f], box):
                    end = f
            start = lo
            out.append({"box": [int(B[0]) - 3, int(B[1]) - 3, int(B[2]) + 3, int(B[3]) + 3],
                        "line": box, "f0": int(start), "f1": int(end),
                        "mode": "inpaint", "n_samples": len(boxes),
                        "why": "brand word inside a burned-in caption; the rest of the "
                               "line is the creator's own copy and stays"})
            print("  %s  word box %s  frames %d-%d  (line %s, %d samples)"
                  % (vid, out[-1]["box"], start, end, box, len(boxes)))
        res[vid] = out
    json.dump(res, open(outp, "w"), indent=1)
    print("wrote %s" % outp)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, "wordbox_b2.json"))
