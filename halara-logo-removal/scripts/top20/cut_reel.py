"""One reel holding every splice, so the whole set can be checked by ear and eye
in a minute instead of by scrubbing twelve files."""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
OUT, DST = sys.argv[1], sys.argv[2]
plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
tr = json.load(open(os.path.join(W, "transcripts_v2.json"), encoding="utf-8"))
files = {f.split("_")[1]: (f, os.path.join(OUT, f))
         for f in os.listdir(OUT) if f.endswith("_clean.mp4")}
tmpd = os.path.join(W, "creel"); os.makedirs(tmpd, exist_ok=True)
parts, rows = [], []
for vid, e in sorted(plan.items(), key=lambda kv: kv[1].get("rank", 99) if isinstance(kv[1], dict) else 99):
    if not isinstance(e, dict) or not e.get("cuts") or vid not in files:
        continue
    name, path = files[vid]
    rank = name.split("_")[0]
    hits = [h for h in tr.get(vid, {}).get("brand_hits", []) if h.get("start") is not None]
    said = hits[0]["seg"][:46].strip() if hits else ""
    fps, dropped = 30.0, 0
    for n, (f0, f1) in enumerate(e["cuts"]):
        t = (f0 - dropped) / fps
        dropped += f1 - f0 + 1
        a, b = max(0, t - 2.6), t + 2.4
        lab = f"#{rank} cut {n+1}  was: \"{said}\"" if said else f"#{rank} cut {n+1}"
        png = os.path.join(tmpd, f"{rank}_{n}.png")
        strip = np.zeros((44, 854, 4), np.uint8); strip[:, :, 3] = 175
        cv2.putText(strip, lab, (10, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.52,
                    (0, 255, 255, 255), 1, cv2.LINE_AA)
        cv2.imwrite(png, strip)
        seg = os.path.join(tmpd, f"{rank}_{n}.mp4")
        subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",path,
            "-i", png,
            "-filter_complex","[0:v]scale=854:480:force_original_aspect_ratio=decrease,"
                              "pad=854:480:(ow-iw)/2:(oh-ih)/2,setsar=1[v];[v][1:v]overlay=0:H-44[o]",
            "-map","[o]","-map","0:a","-c:v","libx264","-crf","30","-preset","veryfast",
            "-c:a","aac","-b:a","160k","-ar","48000","-ac","2", seg], check=True)
        parts.append(seg); rows.append((rank, vid, round(t, 2), f1 - f0 + 1))
lst = os.path.join(tmpd, "l.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-crf","31","-preset","slow","-c:a","aac","-b:a","160k",
                "-movflags","+faststart", DST], check=True)
print("splices:", len(parts))
for r in rows: print("  #%s %s  splice at %.2fs  (%d frames removed)" % r)
print("size %.2f MiB" % (os.path.getsize(DST)/1048576))
