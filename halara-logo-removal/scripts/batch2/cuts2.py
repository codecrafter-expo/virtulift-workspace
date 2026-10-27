"""Turn each reviewed spoken brand mention into a frame-accurate cut.

The window is decided by where the brand word sits in its sentence, because a
word-sized cut is only safe mid-sentence:

  default        cut the brand token alone - "a lot of Halara leggings"
                 becomes "a lot of leggings", which reads clean.
  sentence-final absorb the preposition that would otherwise dangle, so
                 "the magic leggings by Halara." does not become
                 "...the magic leggings by."
  CLAUSE         a hand-listed set where neither of the above leaves a
                 sentence: "It's a brand called Halara." has nothing left once
                 the brand goes, so the whole clause goes.

A first pass absorbed prepositions everywhere and that was worse than useless -
it turned "a pair of Halara's butt lifting leggings" into "a pair butt lifting
leggings". Absorb only at the end of a sentence.

Boundaries are then nudged to the quietest 5ms nearby: a cut through a vowel
clicks, a cut in the gap between words does not.
"""
import os, sys, json, wave, subprocess, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work"); A = os.path.join(W, "audio"); VID = os.path.join(HERE, "videos")
PAD = 0.07
SNAP = 0.055
MERGE = 0.25
ABSORB = {"by", "from", "about", "called", "of", "for", "de", "on", "the", "with"}

# rank -> list of (hit_index_within_video, mode) where mode is:
#   "sent"      cut the whole sentence the hit sits in
#   "to_end"    cut from the hit to the end of its sentence
#   "clause_to" cut from the start of the sentence through the given word
CLAUSE = {
    22: {0: ("to_end", None)},        # ", had a huge price drop today." is not a sentence
    39: {0: ("sent", None)},          # "It's a brand" trails off
    42: {0: ("sent", None)},          # "Leggings." on its own
    44: {0: ("sent", None)},          # "These are"
    49: {1: ("sent", None)},          # "is having a really good deal on these."
    63: {0: ("sent", None)},          # "These are"
    64: {0: ("clause_to", "do,")},    # leaves "it's making leggings that cinch you..."
    65: {1: ("sent", None)},          # "If you don't know anything"
}
# the aligner dropped the leading syllable on this one, so reach further left
EXTRA_LEFT = {(32, 2): 0.22}


def norm(t):
    return re.sub(r"[^a-z]", "", t.lower())


def fps_of(p):
    s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate", "-of", "csv=p=0", p],
                       capture_output=True, text=True).stdout.strip()
    a, b = s.split("/")
    return float(a) / float(b)


def energy(vid):
    w = wave.open(os.path.join(A, vid + ".wav"))
    sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = int(sr * 0.005)
    n = len(a) // hop
    return np.array([np.abs(a[i * hop:(i + 1) * hop]).mean() for i in range(n)]), 0.005


def snap(e, step, t, lo, hi):
    i0, i1 = int(lo / step), min(len(e) - 1, int(hi / step))
    if i1 <= i0:
        return t
    return (i0 + int(np.argmin(e[i0:i1 + 1]))) * step


def locate(rec, hit):
    for s in rec["segments"]:
        for i, w in enumerate(s["words"]):
            if w.get("start") is not None and abs(w["start"] - hit["start"]) < 1e-6 \
               and norm(w["w"]) == norm(hit["word"]):
                return s, i
    return None, None


def timed(ws, j, key, fallback):
    """Word timings can be None; walk outward for the nearest real one."""
    for k in (list(range(j, len(ws))) if key == "start" else list(range(j, -1, -1))):
        if ws[k].get(key) is not None:
            return ws[k][key]
    return fallback


def window(rec, hit, rank, n):
    seg, i = locate(rec, hit)
    if seg is None:
        return None, "unlocated"
    ws = seg["words"]
    mode, arg = CLAUSE.get(rank, {}).get(n, (None, None))
    if mode == "sent":
        return (timed(ws, 0, "start", seg["start"]),
                timed(ws, len(ws) - 1, "end", seg["end"])), "whole sentence"
    if mode == "to_end":
        return (ws[i]["start"], timed(ws, len(ws) - 1, "end", seg["end"])), "hit to sentence end"
    if mode == "clause_to":
        for j in range(i, len(ws)):
            if norm(ws[j]["w"]) == norm(arg):
                return (timed(ws, 0, "start", seg["start"]), ws[j]["end"]), "leading clause"
        return (ws[i]["start"], ws[i]["end"]), "clause word not found - token only"
    lo = i
    at_end = all(not norm(w["w"]) for w in ws[i + 1:])
    if at_end:
        while lo > 0 and norm(ws[lo - 1]["w"]) in ABSORB:
            lo -= 1
    return (ws[lo]["start"], ws[i]["end"]), ("token + dangling preposition" if lo < i else "token")


tr = json.load(open(os.path.join(W, "transcripts_b2.json"), encoding="utf-8"))
PLAN = os.path.join(HERE, "plan2.json")
plan = json.load(open(PLAN, encoding="utf-8")) if os.path.exists(PLAN) else {}

total = 0
for vid, rec in sorted(tr.items(), key=lambda kv: kv[1]["rank"]):
    rank = rec["rank"]
    hits = [h for h in rec["brand_hits"] if h.get("start") is not None]
    if rank == 23:   # scored 0.77 against the gate; confirmed by review
        for s in rec["segments"]:
            for w in s["words"]:
                if norm(w["w"]) == "pilaras":
                    hits.append({"word": w["w"], "start": w["start"], "end": w["end"],
                                 "seg": s["text"]})
    if not hits:
        continue
    hits.sort(key=lambda x: x["start"])
    src = os.path.join(VID, vid + ".mp4")
    fps = fps_of(src)
    e, step = energy(vid)
    wins = []
    for n, h in enumerate(hits):
        wb, why = window(rec, h, rank, n)
        if wb is None:
            print("  #%-3s UNLOCATED %r" % (rank, h["word"]))
            continue
        a = wb[0] - PAD - EXTRA_LEFT.get((rank, n), 0.0)
        b = wb[1] + PAD
        if wins and a - wins[-1][1] < MERGE:
            wins[-1][1] = max(wins[-1][1], b)
            wins[-1][2] += " + " + h["word"]
        else:
            wins.append([max(0.0, a), b, h["word"], why])
    cuts, note = [], []
    for a, b, word, why in wins:
        a2 = snap(e, step, a, max(0, a - SNAP), a + SNAP)
        b2 = snap(e, step, b, b - SNAP, b + SNAP)
        f0, f1 = int(np.floor(a2 * fps)), int(np.ceil(b2 * fps)) - 1
        cuts.append([f0, max(f0, f1)])
        note.append("%r %.2f-%.2fs [%s] %d frames" % (word, a2, b2, why, f1 - f0 + 1))
    ent = plan.setdefault(vid, {})
    ent["rank"] = rank
    ent["fps"] = round(fps, 4)
    ent["cuts"] = cuts
    ent.setdefault("masks", [])
    ent["cut_reason"] = "spoken brand mention removed with the picture: " + "; ".join(note)
    total += len(cuts)
    print("#%-3s %s fps=%.2f  %d cut(s) %s" % (rank, vid, fps, len(cuts), cuts))
    for s in note:
        print("      " + s)

json.dump(plan, open(PLAN, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("\n%d cut windows across %d videos -> plan2.json" % (total, len(plan)))
