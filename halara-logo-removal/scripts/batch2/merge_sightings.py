"""Collect every confirmed sighting from the review runs and merge the ranges.

Two reviews report into two journals, and both over-report by design: a chunk
is 25 pages of one video, so the same stretch of waistband gets reported by
whoever's pages it fell on. Rank 23 alone came back as ten sightings covering
about five actual appearances, and locating each one separately would do the
same work five times over and produce five tracks of the same mark.

So ranges that touch are merged. The merged range keeps every description, not
the first, because the descriptions are what the next stage shows whoever has
to find the glyph - and one reviewer saying "under her hand" is worth more than
three saying "on the waistband".

What is deliberately NOT merged is a gap. Two ranges 300 frames apart are two
appearances with the garment turned away between them, and joining them would
invent a mark in frames nobody saw one in.

Usage: merge_sightings.py OUT.json [journal ...]
"""
import os, sys, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
SESS = ("C:/Users/keita/.claude/projects/"
        "C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/"
        "741bef1c-4397-4618-8712-58664518e59a/subagents/workflows")
JOIN = 12          # ranges closer than this are the same appearance
ALTS = 3           # alternative frames offered to whoever has to find it
SPAN = 150         # longest range one seed is asked to cover; a follow holds 30-140
OVERLAP = 30       # frames shared between consecutive windows, so a join is never a hole


def harvest(paths):
    """Confirmed sightings, with the rank and video taken from the agent label."""
    out = []
    for p in paths:
        if not os.path.exists(p):
            print("  no journal at %s" % p)
            continue
        lab = {}
        for ln in open(p, encoding="utf-8"):
            try:
                d = json.loads(ln)
            except Exception:
                continue
            if d.get("type") == "started":
                lab[d["agentId"]] = d.get("label", "")
            if d.get("type") != "result":
                continue
            r = d.get("result")
            if not isinstance(r, dict) or not r.get("real"):
                continue
            fr = r.get("frames") or []
            if len(fr) != 2:
                continue
            l = lab.get(d["agentId"], "")
            m = re.search(r"#(\d+)@", l)
            if not m:
                continue
            out.append({"rank": int(m.group(1)), "label": l,
                        "f0": min(int(fr[0]), int(fr[1])),
                        "f1": max(int(fr[0]), int(fr[1])),
                        "band": "torso" if "torso" in l else
                                "wide" if "wide" in l else "garment",
                        "reason": r.get("reason", "")})
    return out


def main(outp, journals):
    if not journals:
        journals = [os.path.join(SESS, d, "journal.jsonl")
                    for d in os.listdir(SESS)] if os.path.isdir(SESS) else []
    rows = harvest(journals)
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    r2v = {m["rank"]: str(m["vid"]) for m in batch}

    byvid = {}
    for s in rows:
        vid = r2v.get(s["rank"])
        if not vid:
            continue
        byvid.setdefault((s["rank"], vid), []).append(s)

    merged = []
    for (rank, vid), ss in sorted(byvid.items()):
        ss.sort(key=lambda q: q["f0"])
        cur = None
        for s in ss:
            if cur and s["f0"] <= cur["f1"] + JOIN:
                cur["f1"] = max(cur["f1"], s["f1"])
                cur["parts"].append(s)
            else:
                if cur:
                    merged.append(cur)
                cur = {"rank": rank, "vid": vid, "f0": s["f0"], "f1": s["f1"],
                       "parts": [s]}
        if cur:
            merged.append(cur)

    # A merged range gets as many seeds as its length needs, not one.
    #
    # Merging is right - ten reviewers reporting the same waistband should not
    # become ten locate tasks - but one seed per merged range only works while
    # the range is about as long as a follow can hold. It is not. A blobfollow
    # run held 30-140 frames on shard 0, and rank 62's range was 953 frames
    # merged from 11 sightings: one seed at the midpoint held 32 frames and
    # left 922 unexamined, which then came back as the two largest re-seed gaps
    # in the batch. Rank 56's 582-frame range did the same.
    #
    # So anything longer than a follow's reach is cut into overlapping windows
    # up front. The overlap matters: a seed landing exactly on a boundary where
    # the body is turned would leave a hole at the join.
    pieces = []
    for m in merged:
        lo, hi = m["f0"], m["f1"]
        if hi - lo <= SPAN:
            pieces.append((m, lo, hi))
            continue
        n = -(-(hi - lo) // (SPAN - OVERLAP))
        step = (hi - lo) / float(n)
        for i in range(n):
            a = int(lo + i * step) - (OVERLAP // 2 if i else 0)
            b = int(lo + (i + 1) * step) + (OVERLAP // 2 if i < n - 1 else 0)
            pieces.append((m, max(lo, a), min(hi, b)))

    comp = []
    for m, lo, hi in pieces:
        seed = (lo + hi) // 2
        span = max(1, hi - lo)
        alts = sorted({max(lo, min(hi, lo + span * k // (ALTS + 1)))
                       for k in range(1, ALTS + 1)} - {seed})
        # the longest description wins the headline; the rest ride along, since
        # one reviewer noticing a hand over the mark explains a gap in the track
        ws = sorted((p["reason"] for p in m["parts"]), key=len, reverse=True)
        comp.append({"r": m["rank"], "v": m["vid"], "f0": lo, "f1": hi,
                     "seed": seed, "alts": alts,
                     "what": ws[0][:220] if ws else "",
                     "where": "; ".join(sorted({p["band"] for p in m["parts"]})),
                     "n": len(m["parts"])})
    json.dump(comp, open(outp, "w"), separators=(",", ":"))
    print("%d confirmed sighting(s) -> %d merged range(s) over %d video(s)"
          % (len(rows), len(comp), len({c["v"] for c in comp})))
    for c in sorted(comp, key=lambda q: (q["r"], q["f0"])):
        print("  #%-3d %s  f%-5d-%-5d  (%d sighting(s), %s)"
              % (c["r"], c["v"], c["f0"], c["f1"], c["n"], c["where"]))
    print("wrote", outp)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
