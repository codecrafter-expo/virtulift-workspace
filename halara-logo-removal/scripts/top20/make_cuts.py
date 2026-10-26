"""Turn each spoken brand mention into a frame-accurate cut in plan.json.

Muting read as damage - a hole in the sentence with the mouth still moving - so
the word comes out of the picture as well as the track, leaving a jump cut.

Two details decide whether the splice is audible:
  - the aligner's word boundary clips the first consonant often enough to leave
    an audible "Hal-", so each window is padded;
  - a cut placed mid-vowel clicks, so each boundary is then nudged to the
    quietest 10ms within a short search window. That costs a few frames either
    way and buys a splice that lands in the gap between words.
"""
import os, sys, json, wave, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work"); A = os.path.join(W, "audio"); VID = os.path.join(HERE, "videos")
PAD = 0.07
SNAP = 0.055          # how far a boundary may move to find a quiet spot
MERGE = 0.25


def fps_of(p):
    s = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
                        "stream=r_frame_rate","-of","csv=p=0", p],
                       capture_output=True, text=True).stdout.strip()
    a, b = s.split("/")
    return float(a)/float(b)


def energy(vid):
    w = wave.open(os.path.join(A, vid + ".wav"))
    sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
    hop = int(sr*0.005)
    n = len(a)//hop
    e = np.array([np.abs(a[i*hop:(i+1)*hop]).mean() for i in range(n)])
    return e, 0.005


def snap(e, step, t, lo, hi):
    """Move t into the quietest 5ms frame inside [lo,hi]."""
    i0, i1 = int(lo/step), min(len(e)-1, int(hi/step))
    if i1 <= i0:
        return t
    k = i0 + int(np.argmin(e[i0:i1+1]))
    return k*step


tr = json.load(open(os.path.join(W, "transcripts_v2.json"), encoding="utf-8"))
plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))

changed = []
for vid, rec in sorted(tr.items()):
    hits = [h for h in rec["brand_hits"] if h.get("start") is not None]
    if not hits:
        continue
    entry = plan.setdefault(vid, {"cuts": [], "masks": []})
    if entry.get("cuts"):
        print(f"{vid} already cut - leaving as is")
        continue
    src = os.path.join(VID, vid + ".mp4")
    fps = fps_of(src)
    e, step = energy(vid)
    wins = []
    for h in sorted(hits, key=lambda x: x["start"]):
        a, b = h["start"] - PAD, h["end"] + PAD
        if wins and a - wins[-1][1] < MERGE:
            wins[-1][1] = b
            wins[-1][2] += "+" + h["word"]
        else:
            wins.append([a, b, h["word"]])
    cuts, why = [], []
    for a, b, word in wins:
        a2 = snap(e, step, a, max(0, a-SNAP), a+SNAP)
        b2 = snap(e, step, b, b-SNAP, b+SNAP)
        f0, f1 = int(np.floor(a2*fps)), int(np.ceil(b2*fps)) - 1
        if f1 < f0:
            f1 = f0
        cuts.append([f0, f1])
        why.append(f"{word!r} at {a2:.2f}-{b2:.2f}s ({f1-f0+1} frames)")
    entry["cuts"] = cuts
    entry.setdefault("masks", [])
    entry["cut_reason"] = ("spoken brand mention removed with the picture so the "
                           "silence does not read as damage: " + "; ".join(why))
    entry.setdefault("rank", None)
    changed.append((vid, fps, cuts, why))
    print(f"{vid} fps={fps:.2f} cuts={cuts}")
    for s in why:
        print("    " + s)

json.dump(plan, open(os.path.join(HERE, "plan.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
print(f"\n{len(changed)} video(s) now carry cuts.")
