"""Turn located, box-checked tracks into the per-frame paint lists render3 reads.

Rewritten. The previous version did two things that would have put holes in
clean footage, and both came from trusting a number nobody had looked at.

It seeded `movemask`, the template tracker, from the verify agent's box. That
tracker was later shown to slide onto a bright garment edge and report 101 of
101 frames held; the boxes it was seeded from measured about half unusable. So
the seed was unreliable and the thing consuming it could not refuse a bad seed.

Worse, it ended with this:

    for f in range(m["f0"], m["f1"] + 1):
        frames.setdefault(f, m["box"])

- one box held across the whole reported range wherever the tracker had not
reached. Rank 44's own verifier wrote the warning for it: "the box is valid at
f424 ONLY. Across f334-425 the mark travels ~270 px ... a fixed box over the
whole span would paint a hole in clean fabric." A mark that moves 270px and a
disc that does not move is a stripe of destroyed fabric down the leg.

What replaces it:

  Positions come from `blobfollow` via `locate.py` - a track built by blob
  identity, keyed on what the mark is (small, bright, compact), which a long
  bright edge fails however bright it gets. Every track in the input has also
  had its boxes drawn and looked at; `boxes_on_mark` is the gate.

  A frame the track does not cover is NOT painted. It is reported instead.
  That inversion is the whole point: an uncovered frame is a question for the
  next pass, and painting it blind is how a repair becomes damage. A short
  track is a finding, not a gap to fill.

Usage: paintlist.py LOCATED.json OUTDIR [--follow=DIR]
  LOCATED.json: the locate-marks workflow's `located` array, or its whole
  return value {located: [...], unresolved: [...]}.
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FOLLOW = os.path.join(HERE, "work", "follow")
GROW = 3            # px added to the disc radius, as batch 1's paint_badge was tuned
MAXSTEP = 24        # keyframes further apart than this are not interpolated across


def track_path(followdir, vid, frame):
    """locate.py names a track for the video and the frame it was seeded at."""
    p = os.path.join(followdir, "%s_f%05d.json" % (vid, int(frame)))
    if os.path.exists(p):
        return p
    # tolerate a tag suffix, which locate.py appends when a mark is re-seeded
    for f in sorted(os.listdir(followdir)):
        if f.startswith("%s_f%05d" % (vid, int(frame))) and f.endswith(".json") \
                and not f.endswith("_items.json"):
            return os.path.join(followdir, f)
    return None


def boxes_from(rec):
    """Per-frame boxes, interpolated between keyframes but never across a gap.

    blobfollow stops when the mark leaves and the run resumes at a later seed,
    so two adjacent keyframes can straddle frames in which nothing was tracked.
    Interpolating across that would invent a position - and a position invented
    in frames where the garment turned away is a disc painted on bare fabric.
    """
    ks = sorted(rec.get("keyframes") or [], key=lambda q: q["f"])
    out, skipped = {}, []
    for a, b in zip(ks, ks[1:]):
        span = b["f"] - a["f"]
        if span > MAXSTEP:
            skipped.append((a["f"], b["f"]))
            out[a["f"]] = a["box"]
            continue
        for j in range(span + 1):
            t = j / span if span else 0.0
            out[a["f"] + j] = [a["box"][i] + (b["box"][i] - a["box"][i]) * t
                               for i in range(4)]
    if ks:
        out.setdefault(ks[-1]["f"], ks[-1]["box"])
    return out, skipped


def main(inp, outdir, followdir=FOLLOW, tailpath=None):
    os.makedirs(outdir, exist_ok=True)
    data = json.load(open(inp, encoding="utf-8"))
    items = data.get("located", data) if isinstance(data, dict) else data

    # The second opinion, and it is not a formality. Of 21 tracks the locate
    # pass claimed, a separate reviewer looking at the full sheets rejected 4.
    # Two of those were rejected on rows the FIRST reviewer had already seen and
    # passed - rank 53's f00020 is a blown-out white ellipse in all 14 rows, not
    # a glyph - so this is not only about the tail the old sheet dropped. Two
    # people looking at the same picture disagree often enough to matter when
    # the cost of being wrong is a hole punched in clean footage.
    tail = {}
    if tailpath and os.path.exists(tailpath):
        for t in json.load(open(tailpath, encoding="utf-8")):
            tail[t["name"]] = t

    byvid, refused, trimmed = {}, [], []
    for it in items:
        r = it.get("result") or it
        vid = str(it.get("vid") or r.get("vid") or "")
        # Both gates, not either. "located" says a human-equivalent saw the
        # glyph; "boxes_on_mark" says the boxes that would be painted sit on it.
        # A track that failed the second gate is a correct sighting with wrong
        # coordinates, which is the exact thing that must not reach a renderer.
        if not (r.get("located") and r.get("boxes_on_mark")):
            refused.append((it.get("rank"), vid, r.get("frame"),
                            r.get("bad_rows") or r.get("note") or "not located"))
            continue
        name = "%s_f%05d" % (vid, int(r.get("frame") or 0))
        tc = tail.get(name)
        if tc and not tc.get("all_rows_on_mark"):
            cut = int(tc.get("trim_to") or 0)
            if cut:
                # A run good up to a point is worth keeping up to that point.
                it["_trim_to"] = cut
                trimmed.append((it.get("rank"), name, cut,
                                (tc.get("bad_rows") or "")[:70]))
            else:
                refused.append((it.get("rank"), vid, r.get("frame"),
                                "tail-check: " + (tc.get("bad_rows") or "")[:70]))
                continue
        byvid.setdefault(vid, []).append(it)

    report, total_unpainted = {}, 0
    for vid, marks in sorted(byvid.items()):
        det, notes, uncovered = {}, [], []
        rank = marks[0].get("rank")
        for k, it in enumerate(marks):
            r = it.get("result") or it
            tp = track_path(followdir, vid, r.get("frame"))
            if not tp:
                notes.append("mark %d: NO TRACK FILE for f%s - nothing painted"
                             % (k, r.get("frame")))
                continue
            rec = json.load(open(tp, encoding="utf-8"))
            frames, skipped = boxes_from(rec)
            cut = it.get("_trim_to")
            if cut:
                dropped = [f for f in frames if f > cut]
                frames = {f: b for f, b in frames.items() if f <= cut}
                notes.append("mark %d: TRIMMED at f%d on the tail check - %d "
                             "frame(s) after it dropped" % (k, cut, len(dropped)))
            if not frames:
                notes.append("mark %d: track held no frames" % k)
                continue
            for f, b in frames.items():
                cx = int((b[0] + b[2]) / 2)
                cy = int((b[1] + b[3]) / 2)
                rad = int(max(b[2] - b[0], b[3] - b[1]) / 2) + GROW
                det.setdefault(str(f), []).append(
                    {"x": cx, "y": cy, "r": float(rad), "a": 1})

            rep = it.get("reported") or []
            lo, hi = (int(rep[0]), int(rep[1])) if len(rep) == 2 else (min(frames), max(frames))
            # Contiguous runs, not min..max - the same flaw locate.py had. A
            # track covering the middle of a reported range leaves a gap at
            # EACH end, and min..max then printed the whole range as uncovered
            # including the part just painted. It also matters downstream: the
            # re-seed pass needs the real gaps to aim at, and "f846-998" when
            # f895-934 is already covered would send an agent at frames that
            # are done.
            miss = [f for f in range(lo, hi + 1) if f not in frames]
            runs = []
            for f in miss:
                if runs and f == runs[-1][1] + 1:
                    runs[-1][1] = f
                else:
                    runs.append([f, f])
            if runs:
                uncovered.extend([a, b, b - a + 1] for a, b in runs)
                total_unpainted += len(miss)
            notes.append(
                "mark %d: reported f%d-%d, track f%d-%d, %d frame(s) painted%s%s"
                % (k, lo, hi, min(frames), max(frames), len(frames),
                   "" if not runs else "; NOT painted " +
                   ", ".join("f%d-%d" % (a, b) for a, b in runs),
                   "" if not skipped else "; %d gap(s) left open" % len(skipped)))

        dst = os.path.join(outdir, vid + ".json")
        json.dump(det, open(dst, "w"))
        report[vid] = {"rank": rank, "marks": len(marks),
                       "frames_painted": len(det), "uncovered": uncovered,
                       "notes": notes}
        print("  #%-3s %s  %d mark(s), %d frame(s) painted -> %s"
              % (rank, vid, len(marks), len(det), os.path.basename(dst)))
        for n in notes:
            print("      " + n)

    report["_refused"] = [{"rank": a, "vid": b, "frame": c, "why": d}
                          for a, b, c, d in refused]
    report["_trimmed"] = [{"rank": a, "name": b, "trim_to": c, "why": d}
                          for a, b, c, d in trimmed]
    json.dump(report, open(os.path.join(outdir, "_report.json"), "w"), indent=1)
    print("\n%d video(s) with paint" % len(byvid))
    if refused:
        print("%d track(s) refused - located or box check failed:" % len(refused))
        for a, b, c, d in refused:
            print("   #%-3s %s f%-6s %s" % (a, b, c, str(d)[:70]))
    if trimmed:
        print("%d track(s) trimmed where the tail check found the run going bad:"
              % len(trimmed))
        for a, b, c, d in trimmed:
            print("   #%-3s %-32s kept to f%-6d %s" % (a, b, c, d))
    if total_unpainted:
        print("%d reported frame(s) left UNPAINTED because no checked track "
              "covered them. Re-seed inside those ranges rather than widening "
              "a box over them." % total_unpainted)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    fd = ([x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--follow=")]
          or [FOLLOW])[0]
    tc = ([x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--tailcheck=")]
          or [os.path.join(HERE, "work", "tailcheck.json")])[0]
    main(a[0], a[1], fd, tc)
