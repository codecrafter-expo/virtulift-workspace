"""From two cell labels to a checked, per-frame track, in one command.

The split that makes this work: whoever is looking answers only questions about
a picture - which cell holds the glyph, and later whether the drawn boxes sit on
it - while every coordinate is computed here. Measurement is what forced the
split. Boxes read off a grid by eye were wrong about half the time, and the
repairs that looked most convincing as numbers were the worst when drawn.

Steps, all of them checkable afterwards from the files they write:

  resolve   two cell labels -> a cell box, read out of the JSON cellzoom wrote
  snap      the blob nearest that cell -> a tight seed box
  follow    frame by frame from the seed, by blob identity, until the mark goes
  check     a contact sheet of the followed boxes, for the look that decides it

Usage: locate.py VID SEED_FRAME CELL1 CELL2 LO HI [outtag]
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cellbox, blobfollow, boxcheck

MAXROWS = 24        # hard ceiling on check rows; four pages is still readable


def main(vid, fseed, c1, c2, lo, hi, tag=""):
    vid, fseed, lo, hi = str(vid), int(fseed), int(lo), int(hi)
    cell = cellbox.resolve(vid, fseed, c1, c2)
    box, blob = cellbox.snap(vid, fseed, cell)
    print("cell %s/%s -> %s   seed box %s%s"
          % (c1.upper(), c2.upper(), cell, box,
             "" if blob is None else "  (area %d, contrast %.1f)"
             % (blob["area"], blob["contrast"])))

    name = "%s_f%05d%s" % (vid, fseed, tag)
    trackp = os.path.join(HERE, "work", "follow", name + ".json")
    # follow a little past the reported range: a reviewer reports what they saw
    # on sampled pages, and the mark is usually on screen either side of that
    rec = blobfollow.main(vid, fseed, box, max(0, lo - 40), hi + 40, trackp)
    if rec is None:
        print("NOT FOLLOWED")
        return None

    # Every keyframe is drawn, and every page is named.
    #
    # This used to take kf[::step][:MAXCHECK], which looks like an even sample
    # and is not: with 8 keyframes step is 1, so it drew the FIRST six and
    # silently dropped the last two. With 11 it dropped five. It dropped the
    # tail in every case, and the tail is exactly where a follow drifts - the
    # reason blobfollow trims its ends at all. So "the boxes sit on the mark"
    # was a claim about the first six frames wearing the clothes of a claim
    # about the run. Two reviewers noticed and rendered their own second sheet;
    # the rest had no way to know.
    #
    # boxcheck already paginates at six rows a page, so there was never a need
    # to sample - only to report the pages it wrote.
    kf = rec["keyframes"]
    if len(kf) > MAXROWS:
        # Still too many to look at: sample evenly but KEEP both ends, because
        # the ends are the point.
        idx = sorted({0, len(kf) - 1} |
                     {round(i * (len(kf) - 1) / (MAXROWS - 1)) for i in range(MAXROWS)})
        kf = [kf[i] for i in idx]
    items = [{"vid": vid, "frame": k["f"], "box": k["box"],
              "label": "f%d" % k["f"]} for k in kf]
    ip = os.path.join(HERE, "work", "follow", name + "_items.json")
    json.dump(items, open(ip, "w"), indent=1)
    sheet = os.path.join(HERE, "work", "follow", name + "_check")
    pages = boxcheck.main(ip, sheet) or []
    print("check sheet: %d row(s) over %d page(s)" % (len(items), len(pages)))
    # Say plainly what of the reported range the follow did NOT reach. A run
    # that stops early is either the mark leaving - the honest answer - or the
    # follow losing it, and the two look identical from here. Naming the gap is
    # what lets the next pass re-seed inside it instead of assuming it is clean.
    miss = [f for f in range(lo, hi + 1) if not (rec["f0"] <= f <= rec["f1"])]
    # Contiguous runs, not min-to-max. A run that sits in the middle of the
    # reported range leaves a gap at each end, and printing min..max then
    # claimed the WHOLE range was uncovered including the part just followed.
    # Two reviewers flagged it as self-contradictory and had to guess what it
    # meant, which is a fair reaction to an instrument contradicting itself.
    runs = []
    for f in miss:
        if runs and f == runs[-1][1] + 1:
            runs[-1][1] = f
        else:
            runs.append([f, f])
    gap = ""
    if runs:
        gap = "  UNCOVERED " + ", ".join("f%d-%d" % (a, b) for a, b in runs) \
              + " of the reported range"
    print("reported f%d-%d, followed f%d-%d, held %d frame(s)%s"
          % (lo, hi, rec["f0"], rec["f1"], rec["held"], gap))
    return {"track": trackp, "sheets": pages,
            "f0": rec["f0"], "f1": rec["f1"], "held": rec["held"],
            "uncovered": runs or None}


if __name__ == "__main__":
    a = sys.argv[1:]
    os.makedirs(os.path.join(HERE, "work", "follow"), exist_ok=True)
    main(a[0], a[1], a[2], a[3], a[4], a[5], a[6] if len(a) > 6 else "")
