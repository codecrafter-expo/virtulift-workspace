import subprocess, os, sys, glob, random
NORM, VO, HOOK, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
random.seed(11)
W, H, FPS = 1080, 1920, 24
FONT = "C\:/Windows/Fonts/arialbd.ttf"
CAPDIR = os.path.join(VO, "_caps"); os.makedirs(CAPDIR, exist_ok=True)

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                        "-of","default=nw=1:nk=1",p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

S = lambda i: os.path.join(NORM, f"s{i:02d}.mp4")
C = lambda i: os.path.join(NORM, f"c{i:02d}.mp4")
O = lambda i: os.path.join(NORM, f"o{i:02d}.mp4")
# verified across 3 frames each (20/50/80%). Rejected for burned-in text:
# 0 "Apron Belly Aproved" | 2 "but these never go on sale tho" | 7 bubble | 8 "Finally on Sale!"
# 10 "These leggings hold EVERYTHING in" | 11 "Smoothing and snatching leggings" | 20 bubble
CLEAN_UGC = [1, 3, 4, 5, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 21]
UGC   = [S(i) for i in CLEAN_UGC]
PDP   = [S(i) for i in range(22, 62)]     # owned product photography
OFFER = [S(66), S(68)]                    # Celeste BUY 1 GET 1 FREE statics

# beat -> visuals. Intentional, not a rotation.
PLAN = [
 (HOOK, [UGC[0], UGC[3], UGC[7]]),                        # the braced moment
 ("01", [UGC[1], PDP[9], UGC[8]]),                        # roll-down / dig / see-through
 ("02", [UGC[2], UGC[12]]),                               # resignation
 ("03", [O(0)]),                                          # "These did." - one hard cut, hero
 ("04", [C(2), PDP[3]]),                                  # the three-layer waistband
 ("05", [PDP[23], C(2)]),                                 # it's the whole difference
 ("06", [UGC[4], UGC[9]]),                               # how I stand
 ("07", [UGC[5], UGC[13]]),                               # no adjusting
 ("08", [UGC[6]]),                                       # husband
 ("09", [UGC[6]]),                                        # coworkers
 ("10", [PDP[31], C(0)]),                                 # 30 days
 ("11", [O(1)]),                                          # didn't need it
 ("12", [OFFER[0], OFFER[1]]),                            # BUY 1 GET 1 FREE
 ("13", [OFFER[1], C(0)]),                                # CTA
]
CAPS = {}
for ln in open(os.path.join(VO, "script.tsv"), encoding="utf-8"):
    if ln.strip():
        n, tag, txt = ln.rstrip("\n").split("\t", 2)
        CAPS[n] = txt

GAP = 0.28
segs, marks, t = [], [], 0.0
for n, vis in PLAN:
    d = dur(os.path.join(VO, f"vo_{n}.mp3"))
    span = d + GAP
    each = span / len(vis)
    for p in vis:
        segs.append((p, each))
    marks.append((n, t, t + d))
    t += span
total = round(t, 2)
print(f"cuts={len(segs)}  avg={sum(s[1] for s in segs)/len(segs):.2f}s  total={total}s")

tmp = os.path.join(NORM, "_vsl"); os.makedirs(tmp, exist_ok=True)
lst = os.path.join(tmp, "list.txt")
with open(lst, "w", encoding="utf-8") as fh:
    for i, (p, d) in enumerate(segs):
        sd = dur(p); ss = max(0.0, min(sd - d - 0.05, random.uniform(0, max(0.01, sd - d))))
        o = os.path.join(tmp, f"v{i:03d}.mp4")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ss:.2f}","-t",f"{d:.2f}","-i",p,
                        "-vf",f"fps={FPS},scale={W}:{H},setsar=1","-an","-c:v","libx264",
                        "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",o], check=True)
        fh.write(f"file '{o}'\n")
base = os.path.join(tmp, "base.mp4")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",base], check=True)

# UGC-style burned-in captions, matching the winning clips' convention
draws = []
for n, s0, e0 in marks:
    txt = CAPS[n]
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        if len((cur + " " + w_).strip()) <= 34: cur = (cur + " " + w_).strip()
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    lines = lines[:3]
    cf = os.path.join(CAPDIR, f"cap_{n}.txt")
    open(cf, "w", encoding="utf-8").write("\n".join(lines))
    cfe = cf.replace("\\", "/").replace(":", "\:")
    draws.append(f"drawtext=fontfile='{FONT}':textfile='{cfe}':fontsize=56:fontcolor=white:"
                 f"borderw=7:bordercolor=black@0.92:line_spacing=10:"
                 f"x=(w-text_w)/2:y=h*0.72:enable='between(t,{s0:.2f},{e0+0.18:.2f})'")
vf = ",".join(draws)

ins, fc, labs = ["-i", base], [], []
for i, (n, s0, _) in enumerate(marks):
    ins += ["-i", os.path.join(VO, f"vo_{n}.mp3")]
    ms = int(s0 * 1000)
    fc.append(f"[{i+1}:a]adelay={ms}|{ms}[a{i}]"); labs.append(f"[a{i}]")
fc.append("".join(labs) + f"amix=inputs={len(marks)}:normalize=0:dropout_transition=0[mx]")
fc.append(f"[mx]apad=whole_dur={total},atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]")
fc.append(f"[0:v]{vf},trim=0:{total},setpts=PTS-STARTPTS[vout]")
subprocess.run(["ffmpeg","-v","error","-y"] + ins + ["-filter_complex",";".join(fc),
                "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","slow","-crf","18",
                "-pix_fmt","yuv420p","-profile:v","high","-level","4.1","-r",str(FPS),
                "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart", OUT], check=True)
print("built ->", OUT)
