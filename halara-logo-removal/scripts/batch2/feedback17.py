"""Feed the output scan back into the paint list.

Detecting on the SOURCE keeps missing marks that sit beside a stronger one: the
linker merges them, or the brighter neighbour wins the frame. Detecting on the
RENDER has no such problem - whatever is still visible there is, by definition,
what was missed - so the surviving detections are mapped back to source frame
numbers and added. Repeat until the render's scan returns only look-alikes.

Frame mapping is the cut: frames CUT_A..CUT_B were dropped, so an output frame
at or past CUT_A came from a source frame CUT_LEN higher.

Usage: feedback17.py OUTSCAN.json TRACKS.json "goodids" PAINT.json
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
CUT_A, CUT_B = 14, 27
CUT_LEN = CUT_B - CUT_A + 1


def to_source(o):
    return o if o < CUT_A else o + CUT_LEN


scan, trkf, good, paintf = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
good = {int(x) for x in good.split(",") if x != ""}
trk = json.load(open(trkf))
paint = json.load(open(paintf))

added = 0
for t in trk:
    if t["id"] not in good:
        continue
    pts = {p[0]: p for p in t["pts"]}
    fs = sorted(pts)
    # a mark the render still shows was there before and after too, so reach
    # past the few frames the detector happened to catch it on
    lo, hi = fs[0] - 6, fs[-1] + 6
    for a, b in zip(fs, fs[1:]):
        if 1 < b - a <= 20:
            pa, pb = pts[a], pts[b]
            for j in range(1, b - a):
                tt = j / float(b - a)
                pts[a + j] = [a + j,
                              int(pa[1] + (pb[1] - pa[1]) * tt),
                              int(pa[2] + (pb[2] - pa[2]) * tt),
                              max(pa[3], pb[3]), max(pa[4], pb[4]), 0.0]
    # hold the first and last position across the reach
    first, last = pts[fs[0]], pts[fs[-1]]
    for o in range(lo, fs[0]):
        pts[o] = [o, first[1], first[2], first[3], first[4], 0.0]
    for o in range(fs[-1] + 1, hi + 1):
        pts[o] = [o, last[1], last[2], last[3], last[4], 0.0]

    for o, p in pts.items():
        if o < 0:
            continue
        s = str(to_source(o))
        spot = {"x": int(p[1]), "y": int(p[2]),
                "r": float(max(p[3], p[4]) / 2.0) + 4.0, "a": 1}
        here = paint.setdefault(s, [])
        # "same mark" has to be a TIGHT test. At 0.7 x the larger radius, a
        # genuine second badge 17px from an existing paint was swallowed as a
        # duplicate and shipped. Judge against the smaller radius, and halve it:
        # a redundant paint on smooth fabric costs nothing, a suppressed one
        # costs the whole job.
        if not any((q["x"] - spot["x"]) ** 2 + (q["y"] - spot["y"]) ** 2
                   < (0.5 * min(q["r"], spot["r"])) ** 2 for q in here):
            here.append(spot)
            added += 1

json.dump(paint, open(paintf, "w"))
pf = sorted(int(k) for k in paint)
print("fed back %d spots; paint now on %d frames, %d spots"
      % (added, len(pf), sum(len(v) for v in paint.values())))
