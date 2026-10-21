import subprocess, sys, os, json

VO, VIDEO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
import subprocess as _sp
TOTAL = float(_sp.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",VIDEO],capture_output=True,text=True).stdout.strip())
rows = []
for ln in open(os.path.join(VO, "lines.tsv"), encoding="utf-8"):
    if not ln.strip(): continue
    n, t, txt = ln.rstrip("\n").split("\t", 2)
    rows.append((n, float(t), txt))

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                        "-of","default=nw=1:nk=1",p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

files, starts = [], []
print(f"{'line':5} {'start':>7} {'dur':>6} {'ends':>7}  fit")
for i,(n,t,txt) in enumerate(rows):
    p = os.path.join(VO, f"vo_{n}.mp3")
    if not os.path.exists(p):
        print(f"vo_{n}  MISSING"); continue
    d = dur(p); end = t + d
    nxt = rows[i+1][1] if i+1 < len(rows) else TOTAL
    fit = "OK" if end <= nxt - 0.2 else f"OVERRUN by {end-(nxt-0.2):.2f}s"
    print(f"vo_{n:3} {t:7.1f} {d:6.2f} {end:7.2f}  {fit}")
    files.append(p); starts.append(t)

parts, labs = [], []
for i,(p,t) in enumerate(zip(files, starts)):
    ms = int(t*1000)
    parts.append(f"[{i+1}:a]adelay={ms}|{ms},volume=1.0[a{i}]")
    labs.append(f"[a{i}]")
fc = ";".join(parts) + ";" + "".join(labs) + f"amix=inputs={len(files)}:normalize=0:dropout_transition=0[mix]"
fc += f";[mix]apad=whole_dur={TOTAL},atrim=0:{TOTAL},aresample=48000[aout]"

cmd = ["ffmpeg","-v","error","-y","-i",VIDEO] + sum([["-i",p] for p in files], []) + [
    "-filter_complex", fc, "-map","0:v","-map","[aout]",
    "-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart", OUT]
subprocess.run(cmd, check=True)
print("\nmuxed ->", OUT)
