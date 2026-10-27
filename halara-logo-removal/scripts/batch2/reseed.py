"""Turn the gaps paintlist refused to paint into a second round of locate work.

A confirmed sighting says the mark is present somewhere in a range. A checked
track says where it is, frame by frame, for the part the follow actually held.
The difference between the two is not nothing - on shard 0 it is 1419 frames -
and the whole design of paintlist is that it leaves those alone rather than
stretching a box over them.

Leaving them alone is right. Leaving them UNEXAMINED is not. So each gap of any
size becomes its own locate task, seeded in the middle of the gap instead of
the middle of the original range, which is what the first pass used and why it
kept landing in the part that was already covered.

Two things this deliberately does NOT assume:

  That the mark is in the gap. The body turns, hands cover the hip, the camera
  cuts. locate-marks can answer "not here" and that is a real answer - a gap
  that comes back empty is evidence the run genuinely ended, which is worth
  more than a guess either way.

  That a short gap is worth an agent. A one-to-three frame gap at the head or
  tail of a run is the mark fading in or out, and the follow's own trim is
  usually the reason it is there. MINGAP keeps those out so the agents go where
  the frames are.

Usage: reseed.py REPORT.json SIGHTINGS.json OUT.json [mingap]
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
MINGAP = 8          # gaps shorter than this are the mark fading, not a miss
ALTS = 3


def main(reportp, sightp, outp, mingap=MINGAP):
    rep = json.load(open(reportp, encoding="utf-8"))
    sightings = json.load(open(sightp, encoding="utf-8"))
    if isinstance(sightings, dict):
        sightings = sightings.get("located", [])

    # the original description is the most useful thing to hand the next
    # reviewer: it says what the mark looks like and where on the body it sits,
    # which is exactly what they need to find it somewhere else in the video
    desc = {}
    for s in sightings:
        desc.setdefault(str(s.get("v") or s.get("vid")), []).append(s)

    out, skipped, total = [], 0, 0
    for vid, d in sorted(rep.items()):
        if vid.startswith("_") or not isinstance(d, dict):
            continue
        rank = d.get("rank")
        for g in (d.get("uncovered") or []):
            a, b, n = int(g[0]), int(g[1]), int(g[2])
            total += n
            if n < mingap:
                skipped += n
                continue
            near = None
            for s in desc.get(vid, []):
                if s.get("f0", 0) <= a <= s.get("f1", 0) or s.get("f0", 0) <= b <= s.get("f1", 0):
                    near = s
                    break
            seed = (a + b) // 2
            span = max(1, b - a)
            alts = sorted({max(a, min(b, a + span * k // (ALTS + 1)))
                           for k in range(1, ALTS + 1)} - {seed})
            out.append({
                "r": rank, "v": vid, "f0": a, "f1": b, "seed": seed,
                "alts": alts, "n": n,
                "what": (near or {}).get("what", "")[:150],
                "where": "garment (RE-SEED: this gap sits inside a confirmed "
                         "range but no checked track covered it)",
            })
    out.sort(key=lambda x: -x["n"])
    json.dump(out, open(outp, "w"), separators=(",", ":"))
    print("%d gap(s) worth re-seeding, covering %d frame(s)"
          % (len(out), sum(x["n"] for x in out)))
    print("%d frame(s) in gaps shorter than %d left alone (mark fading at a "
          "run's edge)" % (skipped, mingap))
    print("%d uncovered frame(s) in total" % total)
    print()
    print("%-5s %-22s %-16s %s" % ("rank", "video", "gap", "frames"))
    for x in out[:20]:
        print("%-5s %-22s f%-6d-%-7d %d" % (x["r"], x["v"], x["f0"], x["f1"], x["n"]))
    if len(out) > 20:
        print("... and %d more" % (len(out) - 20))
    print("wrote", outp)
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3],
         int(sys.argv[4]) if len(sys.argv) > 4 else MINGAP)
