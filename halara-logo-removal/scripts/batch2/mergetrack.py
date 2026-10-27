"""Join several tracks of the same mark into one continuous mask.

Template matching does not follow scale, so a card that comes towards the
camera is picked up as several separate runs with holes between them. Rank 41
is three runs - f169-174, f196-214, f217-246 - and the holes are not the mark
leaving: looked at frame by frame, the card is on screen the whole time, just
motion-blurred, and for four frames turned to a blank green back.

Leaving the holes uncovered would leave a legible logo on the blurred frames.
Linear interpolation across them is a guess about a path the tracker could not
follow. So inside a hole the box becomes the union of the two sightings that
bracket it: certain to contain the mark wherever it went, and the cost is
painting a little more of a flat green card, which is invisible.

render3 holds rather than interpolates across a gap wider than 4*hold, so the
output is keyframed densely enough that no gap remains for it to hold across.

Usage: mergetrack.py OUT.json LABEL TRACK.json [TRACK.json ...]
"""
import os, sys, json

EVERY = 3
PAD = 3


def per_frame(rec):
    """Expand one track's keyframes to a box per frame."""
    ks = sorted(rec["keyframes"], key=lambda k: k["f"])
    out = {}
    for a, b in zip(ks, ks[1:]):
        span = b["f"] - a["f"]
        if span <= 0:
            continue
        for j in range(span + 1):
            t = j / span
            out[a["f"] + j] = [a["box"][i] + (b["box"][i] - a["box"][i]) * t
                               for i in range(4)]
    if ks:
        out.setdefault(ks[-1]["f"], ks[-1]["box"])
    return out


def main(outp, label, paths):
    byf = {}
    spans = []
    for p in paths:
        rec = json.load(open(p))
        pf = per_frame(rec)
        spans.append((min(pf), max(pf)))
        for f, b in pf.items():
            byf[f] = b if f not in byf else [min(byf[f][0], b[0]), min(byf[f][1], b[1]),
                                             max(byf[f][2], b[2]), max(byf[f][3], b[3])]
    if not byf:
        print("nothing to merge"); return None
    lo, hi = min(byf), max(byf)
    holes = []
    f = lo
    while f <= hi:
        if f not in byf:
            s = f
            while f <= hi and f not in byf:
                f += 1
            holes.append((s, f - 1))
            a, b = byf[s - 1], byf[f]
            u = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
            for g in range(s, f):
                byf[g] = u
        f += 1
    keys = [f for f in range(lo, hi + 1) if (f - lo) % EVERY == 0]
    if hi not in keys:
        keys.append(hi)
    kf = [{"f": f, "box": [int(byf[f][0]) - PAD, int(byf[f][1]) - PAD,
                           int(byf[f][2]) + PAD, int(byf[f][3]) + PAD]} for f in keys]
    rec = {"mode": "inpaint", "keyframes": kf, "hold": 2, "f0": lo, "f1": hi,
           "label": label, "merged_from": [os.path.basename(p) for p in paths],
           "segments": sorted(spans),
           "holes_filled": holes,
           "why": "one mark, picked up as several runs because template matching does "
                  "not follow scale; the holes are motion blur, not the mark leaving, "
                  "so they are covered by the union of the sightings either side"}
    json.dump(rec, open(outp, "w"), indent=1)
    print("%s: f%d-%d from %d run(s), %d hole(s) %s, %d keyframes -> %s"
          % (label, lo, hi, len(paths), len(holes), holes, len(kf), outp))
    return rec


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
