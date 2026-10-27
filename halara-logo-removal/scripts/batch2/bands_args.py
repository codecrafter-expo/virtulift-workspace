"""Rebuild the exact args bands-review.js was launched with.

The Workflow tool does not persist args beside the run, so a resume needs them
reconstructed. Everything here is derived from files on disk rather than
remembered, which is the point: the page sets come from counting the pages, and
the twelve dropped sightings come back out of the first review's own journal.

Resume matches a cached agent on a hash of (prompt, opts), not on position, so
the order of `sets` does not matter - only that the same chunks and the same
sighting text come out the other side.

Two card paths are confirmed from the prompts of agents that actually ran:
torso used refband_torso.png, garment used refcard2.png. No wide agent has run
yet, so nothing can confirm card_wide; refwide.png is the one built for that
band, calibrated on rank 41's packaging rather than on the small glyph the band
cannot resolve.

Usage: bands_args.py OUT.json
"""
import os, sys, json, glob, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
SESS = ("C:/Users/keita/.claude/projects/"
        "C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/"
        "741bef1c-4397-4618-8712-58664518e59a/subagents/workflows")
RUN_G = "wf_f6d35158-2ad"
RENDERS = ("C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
           "remove-halara-videos-934527/halara-logo-removal/renders/top20")
# ranks whose sightings the old cap trimmed before anything verified them
DROPPED_RANKS = (31, 44, 45, 49)


def sets():
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    r2 = {str(m["vid"]): m["rank"] for m in batch}
    out = []
    for band in ("torso", "wide"):
        vids = sorted({os.path.basename(p).split("_" + band + "_")[0]
                       for p in glob.glob(os.path.join(W, "bands", "*_%s_p*.png" % band))})
        for v in vids:
            n = len(glob.glob(os.path.join(W, "bands", "%s_%s_p*.png" % (v, band))))
            out.append({"r": r2.get(v, 0), "v": v, "b": band, "p": n})
    stems = sorted({re.sub(r"_p\d+\.png$", "", os.path.basename(p))
                    for p in glob.glob(os.path.join(W, "gsweep2", "b1_*_p*.png"))})
    for s in stems:
        m = re.match(r"b1_(\d+)_(\d+)_clean$", s)
        if not m:
            continue
        n = len(glob.glob(os.path.join(W, "gsweep2", "%s_p*.png" % s)))
        out.append({"r": int(m.group(1)), "v": m.group(2), "b": "garment",
                    "p": n, "w": 1})
    return out


def dropped():
    """The sightings the first run found and never verified, from its journal."""
    p = os.path.join(SESS, RUN_G, "journal.jsonl")
    lab, said, verified = {}, [], collections.Counter()
    for ln in open(p, encoding="utf-8"):
        try:
            d = json.loads(ln)
        except Exception:
            continue
        if d.get("type") == "started":
            lab[d["agentId"]] = d.get("label", "")
        elif d.get("type") == "result":
            l = lab.get(d["agentId"], "")
            if l.startswith("look:") and isinstance(d.get("result"), dict):
                rank = int(l.split(":")[1].split("p")[0].lstrip("#"))
                for s in (d["result"].get("sightings") or []):
                    said.append((rank, s))
            elif l.startswith("verify:"):
                verified[(int(l.split("#")[1].split("@")[0]),
                          int(l.split("@")[1]))] += 1
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    r2v = {m["rank"]: str(m["vid"]) for m in batch}
    seen = collections.Counter()
    out = []
    for rank, s in said:
        if rank not in DROPPED_RANKS:
            continue
        lo = s.get("frame_lo")
        seen[(rank, lo)] += 1
        if seen[(rank, lo)] <= verified[(rank, lo)]:
            continue                     # this one did get a verifier
        out.append({"r": rank, "v": r2v[rank], "lo": lo,
                    "hi": s.get("frame_hi"), "what": s.get("what"),
                    "where": s.get("where"), "c": s.get("confidence")})
    return out


if __name__ == "__main__":
    a = {
        "kalo": HERE.replace("\\", "/"),
        "renders": RENDERS,
        "card_torso": (W + "/refband_torso.png").replace("\\", "/"),
        "card_wide": (W + "/refwide.png").replace("\\", "/"),
        "card_garment": (W + "/refcard2.png").replace("\\", "/"),
        "sets": sets(),
        "dropped": dropped(),
    }
    json.dump(a, open(sys.argv[1], "w"), indent=1)
    per = collections.Counter(s["b"] + ("/b1" if s.get("w") else "") for s in a["sets"])
    pages = sum(s["p"] for s in a["sets"])
    chunks = sum(-(-s["p"] // 25) for s in a["sets"])
    print("sets: %s" % dict(per))
    print("%d page-set(s), %d pages, %d chunks, %d dropped sighting(s)"
          % (len(a["sets"]), pages, chunks, len(a["dropped"])))
    for d in a["dropped"]:
        print("   dropped #%-3d f%-5s %s" % (d["r"], d["lo"], d["c"]))
    print("wrote", sys.argv[1])
