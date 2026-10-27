"""Turn confirmed garment sightings into the per-frame paint lists render3 reads.

The review reports a box and a frame range for each mark it confirmed at full
resolution. render3 paints discs from a {frame: [{x,y,r}]} map, which is what
the first batch used and what paint_badge was tuned against, so that is the
shape produced here.

Two things this does rather than take on trust:

  it re-seeds the track. A box the reviewer read at one frame is correct at that
  frame; across the rest of the range the garment has moved. So each confirmed
  sighting is handed to the same template tracker used for the moving wordmarks,
  seeded at the frame the reviewer actually looked at, and the per-frame
  positions come from that - not from holding one box over the whole range.

  it keeps the reviewer's range as a floor, not a ceiling. If the tracker holds
  the mark past the reported end, the extra frames are painted too; a mark is
  not less present because nobody looked at that frame.

Usage: paintlist.py CONFIRMED.json OUTDIR
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import movemask

VID = os.path.join(HERE, "videos")
GROW = 3


def main(inp, outdir):
    os.makedirs(outdir, exist_ok=True)
    items = json.load(open(inp))
    if isinstance(items, dict):
        items = items.get("confirmed", [])
    byvid = {}
    for it in items:
        v = it.get("verdict") or {}
        if not v.get("real"):
            continue
        box = v.get("box") or []
        fr = v.get("frames") or []
        if len(box) != 4 or len(fr) != 2:
            print("  skip %s: verdict has no usable box/frames" % it.get("vid"))
            continue
        byvid.setdefault(str(it["vid"]), []).append(
            {"box": [int(x) for x in box], "f0": int(fr[0]), "f1": int(fr[1]),
             "rank": it.get("rank"), "reason": v.get("reason", "")})

    report = {}
    for vid, marks in sorted(byvid.items()):
        path = os.path.join(VID, vid + ".mp4")
        det, notes = {}, []
        for k, m in enumerate(marks):
            seed = (m["f0"] + m["f1"]) // 2
            tmp = os.path.join(outdir, "_t_%s_%d.json" % (vid, k))
            lo = max(0, m["f0"] - 45)
            hi = m["f1"] + 45
            rec = None
            try:
                rec = movemask.main(path, tmp, seed, m["box"], lo, hi,
                                    "rank%s mark %d" % (m["rank"], k))
            except Exception as e:
                notes.append("mark %d: tracker failed (%s)" % (k, str(e)[:70]))
            frames = {}
            if rec:
                ks = sorted(rec["keyframes"], key=lambda q: q["f"])
                for a, b in zip(ks, ks[1:]):
                    span = b["f"] - a["f"]
                    for j in range(span + 1):
                        t = j / span if span else 0
                        frames[a["f"] + j] = [a["box"][i] + (b["box"][i] - a["box"][i]) * t
                                              for i in range(4)]
                if ks:
                    frames.setdefault(ks[-1]["f"], ks[-1]["box"])
            # the reviewer's own range is painted whatever the tracker did
            for f in range(m["f0"], m["f1"] + 1):
                frames.setdefault(f, m["box"])
            for f, b in frames.items():
                cx = int((b[0] + b[2]) / 2); cy = int((b[1] + b[3]) / 2)
                r = int(max(b[2] - b[0], b[3] - b[1]) / 2) + GROW
                det.setdefault(str(f), []).append({"x": cx, "y": cy, "r": float(r), "a": 1})
            notes.append("mark %d: reviewer f%d-%d -> painted f%d-%d (%s)"
                         % (k, m["f0"], m["f1"], min(frames), max(frames),
                            m["reason"][:60]))
            if os.path.exists(tmp):
                os.remove(tmp)
        dst = os.path.join(outdir, vid + ".json")
        json.dump(det, open(dst, "w"))
        report[vid] = {"rank": marks[0]["rank"], "marks": len(marks),
                       "frames_painted": len(det), "notes": notes}
        print("  #%-3s %s  %d mark(s), %d frame(s) painted -> %s"
              % (marks[0]["rank"], vid, len(marks), len(det), os.path.basename(dst)))
        for n in notes:
            print("      " + n)
    json.dump(report, open(os.path.join(outdir, "_report.json"), "w"), indent=1)
    print("\n%d video(s) with paint" % len(report))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
