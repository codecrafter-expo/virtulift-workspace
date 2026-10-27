"""Halara's product names, as a separate list the owner can apply or not.

The brief was Halara mentions and logos. A product line name is neither, quite:
'Sew Cinch' and 'Rumpalicious' are Halara's names for a garment feature, and in
the sentences they appear in they read as descriptions, not as branding. But
they are searchable, and a viewer who types one lands on Halara - so whether
they go is a call about what the footage is for, not a technical one.

So they are not folded into the plan. They are costed here, with the exact
windows, ready to apply in one pass if the answer is yes.

What this does NOT include is 'UltraSculpt', which Celeste uses for its own
legging, and #64's 'cinch', which is the ordinary verb - 'leggings that cinch
you from the front'. A pattern match on the word alone would have cut a piece
of plain English out of a sentence that never mentioned a product.

Usage: prodcuts.py OUT.json
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))

# vid -> list of (first word, last word, what it is)
NAMES = {
    "7500400789542849838": [("Rumpalicious", "Rumpalicious", "product line"),
                            ("Rumpalicious", "Rumpalicious", "product line")],
}
# spans given as explicit word sequences so a word is never cut by position alone
WANT = {
    29: [("rumpalicious",), ("rumpalicious",)],
    51: [("sew", "cinch")],
    55: [("sew", "cinched")],
    56: [("rumpy", "lift")],
    61: [("sew", "cinch")],
}
PAD = 0.06


def norm(w):
    return "".join(c for c in w.lower() if c.isalpha())


def main(outp):
    t = json.load(open(os.path.join(HERE, "work", "transcripts_b2.json"), encoding="utf-8"))
    out, total = {}, 0
    for vid, v in sorted(t.items(), key=lambda kv: kv[1]["rank"]):
        rank = v["rank"]
        if rank not in WANT:
            continue
        words = [(w, s) for s in v.get("segments", []) for w in s.get("words", [])]
        wins = []
        used = set()
        for seq in WANT[rank]:
            for i in range(len(words)):
                if i in used:
                    continue
                got = [norm(words[i + j][0]["w"]) if i + j < len(words) else ""
                       for j in range(len(seq))]
                # the transcript word must contain the target, not merely share a
                # prefix with it: matching both directions made 'rump' in 'my
                # saggy rump' answer to 'rumpalicious', cutting a word about the
                # speaker's own body instead of the product name.
                if all(g.startswith(s) for g, s in zip(got, seq)):
                    a = words[i][0]["start"] - PAD
                    b = words[i + len(seq) - 1][0]["end"] + PAD
                    wins.append({"t0": round(max(0.0, a), 3), "t1": round(b, 3),
                                 "words": " ".join(words[i + j][0]["w"]
                                                   for j in range(len(seq))),
                                 "context": " ".join(words[k][0]["w"]
                                                     for k in range(max(0, i - 6),
                                                                    min(len(words), i + len(seq) + 6)))})
                    used.update(range(i, i + len(seq)))
                    break
        if wins:
            out[vid] = {"rank": rank, "windows": wins}
            total += len(wins)
            for w in wins:
                print("  #%-3d %6.2f-%-6.2f %-14r  ...%s..."
                      % (rank, w["t0"], w["t1"], w["words"], w["context"][:72]))
    out["_note"] = ("Halara product-line names, NOT applied. %d window(s) across %d "
                    "video(s). Excludes 'UltraSculpt' (Celeste's own product name too) "
                    "and #64 'cinch' (the verb, not a product)."
                    % (total, len(out)))
    json.dump(out, open(outp, "w"), indent=1)
    print("wrote %s: %d window(s), %d video(s)" % (outp, total, len(out) - 1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "work", "prodcuts.json"))
