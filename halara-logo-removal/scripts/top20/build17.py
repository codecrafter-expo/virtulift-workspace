"""Assemble the two inputs #17 needs: where the hang tag is, and where the
garment marks are.

Tag boxes come from the colour detector, with the OCR boxes unioned in: the
colour test loses the card wherever it is blown out, and those are exactly the
frames where the wordmark is most legible. Short holes inside a run are bridged
by interpolation, because a card does not blink out for four frames.

Garment marks are the linked tracks that survived review by eye. The tag's own
printing is deliberately NOT in this list - painting a disc over the card would
undo the tag repair - and neither are the look-alikes the detector produced:
fingernails, teeth, hair, a lip highlight, a fabric seam, a black 'moono' disc
and the TikTok reply sticker.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
N = 613

# Tracks confirmed by eye as the mark ON A GARMENT, from two detector passes.
# The strict pass misses the middle of the clip entirely, where the glyph sits
# on mid-tone fabric; the loose pass finds it but also finds every fingernail in
# the video, so both were reviewed as tracks and only these kept.
# The tag's OWN printing is deliberately absent from both lists - painting a
# disc of inpainted fabric over the card would undo the tag repair.
SOURCES = [
    ("trk17.json",   [0, 14, 21, 25, 30, 34, 37, 41, 45, 53, 61, 68, 69, 78]),
    ("trk17lo.json", [25, 46, 50, 59, 77, 102, 164, 225]),
    # A THIRD population, from a shape-only disc detector. The small white badge
    # on these leggings never cleared the glyph-template gate at any threshold,
    # so neither pass above reported it - and re-scanning the render with those
    # same detectors could not have found it either. It took a detector with no
    # opinion about what is printed inside the disc to see them at all.
    ("trkdiscsrc17.json",
     [0, 1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 13, 14, 15, 16, 19, 20]),
]
BRIDGE = 20          # a hole shorter than this inside a run is the detector blinking

tag = json.load(open(os.path.join(W, "tag17.json")))
ocr = json.load(open(os.path.join(W, "ocr17.json")))["hits"]

def _overlap(a, b):
    """Area of intersection as a fraction of b."""
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    ab = max(1, (b[2] - b[0]) * (b[3] - b[1]))
    return ix * iy / float(ab)


boxes = {}
for k, v in tag.items():
    boxes[int(k)] = {"cards": [d["box"] for d in v]}
for k, v in ocr.items():
    boxes.setdefault(int(k), {})["text"] = v[0]["box"]

# Pick the card that actually holds the wordmark. The colour detector returns
# the largest green region, and the largest green thing in frame is sometimes
# the creator's sweatshirt at the bottom of the shot while the tag is up at the
# top - repairing that region does nothing to the wordmark and the brand ships.
for f, e in boxes.items():
    cards = e.pop("cards", [])
    txt = e.get("text")
    if txt is not None:
        best = max(cards, key=lambda c: _overlap(c, txt)) if cards else None
        if best is None or _overlap(best, txt) < 0.35:
            e["card"] = txt                 # trust the reader over the colour
        else:
            # union, not either one: the colour box is often narrower than the
            # word it sits under, and anything outside the region is not
            # searched, which is how "Hala" survives while "ra" is repaired
            e["card"] = [min(best[0], txt[0]), min(best[1], txt[1]),
                         max(best[2], txt[2]), max(best[3], txt[3])]
    elif cards:
        e["card"] = cards[0]
    else:
        boxes[f] = None
boxes = {f: e for f, e in boxes.items() if e}

ks = sorted(boxes)
bridged = 0
for a, b in zip(ks, ks[1:]):
    gap = b - a
    if 1 < gap <= BRIDGE:
        ca, cb = boxes[a]["card"], boxes[b]["card"]
        for j in range(1, gap):
            t = j / float(gap)
            boxes[a + j] = {"card": [int(ca[i] + (cb[i] - ca[i]) * t) for i in range(4)]}
            bridged += 1

out_tag = {str(f): boxes[f] for f in sorted(boxes)}
json.dump(out_tag, open(os.path.join(W, "tagboxes17.json"), "w"))
print("tag frames %d of %d (%.0f%%), %d bridged"
      % (len(out_tag), N, 100.0 * len(out_tag) / N, bridged))

paint = {}
kept = total = 0
for fname, wanted in SOURCES:
    trk = json.load(open(os.path.join(W, fname)))
    total += len(trk)
    for t in trk:
        if t["id"] not in wanted:
            continue
        kept += 1
        pts = {p[0]: p for p in t["pts"]}
        fs = sorted(pts)
        # The disc detector only sees the badge when it is square-on and sharp;
        # between those moments it is still there, just oblique or blurred, so
        # its holes are bridged much further than a glyph track's.
        hole = 25 if fname == "trkdiscsrc17.json" else 8
        for a, b in zip(fs, fs[1:]):
            if 1 < b - a <= hole:          # fill a detection hole along the track
                pa, pb = pts[a], pts[b]
                for j in range(1, b - a):
                    tt = j / float(b - a)
                    pts[a + j] = [a + j,
                                  int(pa[1] + (pb[1] - pa[1]) * tt),
                                  int(pa[2] + (pb[2] - pa[2]) * tt),
                                  max(pa[3], pb[3]), max(pa[4], pb[4]), 0.0]
        for f, p in pts.items():
            spot = {"x": int(p[1]), "y": int(p[2]),
                    "r": float(max(p[3], p[4]) / 2.0), "a": 1}
            here = paint.setdefault(str(f), [])
            # the two passes find the same mark; keep one paint per place
            if not any((s["x"] - spot["x"]) ** 2 + (s["y"] - spot["y"]) ** 2
                       < (0.7 * max(s["r"], spot["r"])) ** 2 for s in here):
                here.append(spot)

# Marks the detector never found at any threshold, seeded by hand from a frame
# where they are plainly visible and then tracked. Both roundels of a pair sit
# on the same garment a few centimetres apart; the detector reported one of them
# and nothing in its output said the other existed.
SEEDED = [("seed17b.json", 520, 560, 34.0)]
for fname, a, b, r in SEEDED:
    fp = os.path.join(W, fname)
    if not os.path.exists(fp):
        continue
    sd = json.load(open(fp))
    added = 0
    for k, v in sd.items():
        f = int(k)
        if not (a <= f <= b):
            continue
        spot = {"x": int(v[0]["x"]), "y": int(v[0]["y"]), "r": r, "a": 1}
        here = paint.setdefault(str(f), [])
        if not any((s2["x"] - spot["x"]) ** 2 + (s2["y"] - spot["y"]) ** 2
                   < (0.7 * max(s2["r"], r)) ** 2 for s2 in here):
            here.append(spot); added += 1
    print("seeded %s: +%d spots" % (fname, added))

json.dump(paint, open(os.path.join(W, "paint17.json"), "w"))
pf = sorted(int(k) for k in paint)
print("garment tracks kept %d of %d; paint on %d frames, %d spots"
      % (kept, total, len(pf), sum(len(v) for v in paint.values())))
runs, a, p = [], pf[0], pf[0]
for f in pf[1:]:
    if f - p > 1:
        runs.append((a, p)); a = f
    p = f
runs.append((a, p))
print("paint runs:", runs)
