"""One short reel holding the moment of every audio fix, so the whole set can be
checked by ear in a minute instead of by scrubbing ten files."""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
OUT, DST = sys.argv[1], sys.argv[2]
tr = json.load(open(os.path.join(W, "transcripts_v2.json"), encoding="utf-8"))
plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
files = {f.split("_")[1]: (f, os.path.join(OUT, f))
         for f in os.listdir(OUT) if f.endswith("_clean.mp4")}

parts, tmpd = [], os.path.join(W, "reel"); os.makedirs(tmpd, exist_ok=True)
rows = []
for vid, rec in sorted(tr.items(), key=lambda kv: files.get(kv[0], ("99",))[0]):
    hits = [h for h in rec["brand_hits"] if h.get("start") is not None]
    if not hits or vid not in files or plan.get(vid, {}).get("cuts"):
        continue
    name, path = files[vid]
    rank = name.split("_")[0]
    h = hits[0]
    a = max(0, h["start"] - 2.6); b = h["end"] + 2.4
    # fontconfig is broken on this box, so drawtext segfaults; draw the caption
    # into a PNG with OpenCV and overlay that instead.
    lab = f"#{rank}  heard before: \"{h['seg'][:46].strip()}\""
    png = os.path.join(tmpd, f"{rank}.png")
    strip = np.zeros((44, 854, 4), np.uint8)
    strip[:, :, 3] = 170
    cv2.putText(strip, lab, (10, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 255, 255, 255), 1,
                cv2.LINE_AA)
    cv2.imwrite(png, strip)
    seg = os.path.join(tmpd, f"{rank}.mp4")
    subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",path,
        "-i", png,
        "-filter_complex","[0:v]scale=854:480:force_original_aspect_ratio=decrease,"
                          "pad=854:480:(ow-iw)/2:(oh-ih)/2[v];[v][1:v]overlay=0:H-44[o]",
        "-map","[o]","-map","0:a",
        "-c:v","libx264","-crf","30","-preset","veryfast","-c:a","aac","-b:a","160k",
        "-ar","48000","-ac","2", seg], check=True)
    parts.append(seg); rows.append((rank, vid, h["word"], round(h["start"],2)))

lst = os.path.join(tmpd, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-crf","30","-preset","slow","-c:a","aac","-b:a","160k",
                "-movflags","+faststart", DST], check=True)
print("excerpts:", len(parts))
for r in rows: print("  #%s %s  word=%r at %.2fs" % r)
print("size %.2f MiB" % (os.path.getsize(DST)/1048576))
