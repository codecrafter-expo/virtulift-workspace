"""Silence every spoken brand mention without touching the picture.

The mentions are single words, 0.16-0.79s long, sitting mid-sentence. Cutting
them would mean a jump cut inside a sentence and a re-encode of video that has
already been verified frame by frame, so instead the existing render's video
stream is copied through untouched and only the audio is rebuilt from the
source with those windows muted. The sentence still reads - "these are the ___
butt lifting leggings" - and nothing else about the delivered file changes.

Windows are padded, because an aligner's word boundary clips the first
consonant often enough to leave an audible "Hal-".
"""
import os, sys, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work"); VID = os.path.join(HERE, "videos")
OUT = sys.argv[1]
PAD = 0.07
MERGE = 0.25          # windows closer than this become one, to avoid a stutter

tr = json.load(open(os.path.join(W, "transcripts_v2.json"), encoding="utf-8"))
plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
rank = {v: plan[v]["rank"] for v in plan if "rank" in plan[v]}
names = {os.path.basename(p).split("_")[1]: p for p in
         [os.path.join(OUT, f) for f in os.listdir(OUT) if f.endswith(".mp4")]}

done = []
for vid, rec in sorted(tr.items(), key=lambda kv: int(names.get(kv[0], "99_").rsplit("\\", 1)[-1].split("_")[0])
                       if kv[0] in names else 99):
    hits = [h for h in rec["brand_hits"] if h.get("start") is not None]
    if not hits or vid not in names:
        continue
    if plan.get(vid, {}).get("cuts"):
        # the window is already gone with the cut frames
        print(f"{vid} skipped - the mention falls inside a cut already applied")
        continue
    wins = []
    for h in sorted(hits, key=lambda x: x["start"]):
        a, b = h["start"] - PAD, h["end"] + PAD
        if wins and a - wins[-1][1] < MERGE:
            wins[-1][1] = b
        else:
            wins.append([a, b])
    src = os.path.join(VID, vid + ".mp4")
    cur = names[vid]
    tmp = cur.replace("_clean.mp4", "_clean_tmp.mp4")
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in wins)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-i", cur, "-i", src,
           "-filter_complex", f"[1:a]volume=0:enable='{expr}'[a]",
           "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", tmp]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"{vid} FAILED: {r.stderr.strip()[:200]}")
        continue
    os.replace(tmp, cur)
    done.append((vid, wins, [h["word"] for h in hits]))
    print(f"{vid} muted {len(wins)} window(s): "
          + ", ".join(f"{a:.2f}-{b:.2f}s" for a, b in wins)
          + "   words=" + ",".join(h["word"] for h in hits))

print(f"\n{len(done)} video(s) had audio rebuilt; video streams copied, not re-encoded.")
