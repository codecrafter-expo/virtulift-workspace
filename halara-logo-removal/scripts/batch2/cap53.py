"""The caption masks the hand-written job list missed.

wordbox.py carried six videos in a dict typed out by hand. Re-derived from the
reader's own output, batch two has eight videos with brand text on screen, and
rank 53 - which shows 'THESE HALARA BUTT' early and 'GRABYOUR HALARA' in the
same caption slot later - was in neither the mask plan nor the cut plan. It
would have shipped with the brand burned into the picture.

So this does not take a frame range on trust either. Both the first and last
frame of each caption are found by stepping one frame at a time until the
reader stops seeing the brand, and the word's box inside the line is measured
from several frames rather than estimated once.

Usage: cap53.py OUT.json
"""
import os, sys, json, re
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wordbox

VIDEO = os.path.join(HERE, "videos", "7455499514678381870.mp4")
# (line box from the reader, a frame the brand is certainly up, search bounds)
JOBS = [([177, 871, 399, 913], 60, 0, 200),
        ([184, 875, 394, 912], 990, 900, 1100)]


def main(outp):
    out = []
    for line, seed, lo_b, hi_b in JOBS:
        frames, w, h = wordbox.frames_of(VIDEO, set(range(max(0, lo_b), hi_b + 1, 1)))
        present = {f: wordbox.line_present(frames[f], line) for f in sorted(frames)}
        # walk out from the seed; a one-frame reader miss must not end the run
        f0 = seed
        miss = 0
        for f in range(seed, max(0, lo_b) - 1, -1):
            if present.get(f):
                f0, miss = f, 0
            else:
                miss += 1
                if miss > 3:
                    break
        f1, miss = seed, 0
        for f in range(seed, hi_b + 1):
            if present.get(f):
                f1, miss = f, 0
            else:
                miss += 1
                if miss > 3:
                    break
        samp = sorted({int(f0 + k * (f1 - f0) / 6) for k in range(7)})
        boxes = [b for f in samp if f in frames
                 and (b := wordbox.word_in_line(frames[f], line))]
        if not boxes:
            print("  no word box for line %s" % line)
            continue
        B = np.median(np.array(boxes), axis=0).astype(int)
        out.append({"box": [int(B[0]) - 3, int(B[1]) - 3, int(B[2]) + 3, int(B[3]) + 3],
                    "line": line, "f0": int(f0), "f1": int(f1), "mode": "inpaint",
                    "n_samples": len(boxes),
                    "why": "brand word inside a burned-in caption; the rest of the line "
                           "is the creator's own copy and stays"})
        print("  line %s -> word %s  frames %d-%d  (%d samples)"
              % (line, out[-1]["box"], f0, f1, len(boxes)))
    json.dump({"7455499514678381870": out}, open(outp, "w"), indent=1)
    print("wrote %s" % outp)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "work", "cap53.json"))
