import subprocess, os, sys, glob, json, random
NORM, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(7)
W, H, FPS = 1080, 1920, 24
FONT = "C\:/Windows/Fonts/arialbd.ttf"

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                        "-of","default=nw=1:nk=1",p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

ITEMS = [  # n, chip, label, chip colour
 ("00", None,        None,              None),
 ("01","WORTH IT",   "POCKETS",         "0x2ECC71"),
 ("02","WORTH IT",   "NO FRONT SEAM",   "0x2ECC71"),
 ("03","WORTH IT",   "TALL WAISTBAND",  "0x2ECC71"),
 ("04","SKIP",       "4-WAY STRETCH",   "0x95A5A6"),
 ("05","NICE",       "THE GUSSET",      "0x3498DB"),
 ("06","SKIP",       "DRAWSTRING",      "0x95A5A6"),
 ("07","SKIP",       "FLEECE LINING",   "0x95A5A6"),
 ("08","SKIP",       "COMPRESSION",     "0x95A5A6"),
 ("09","RUINS IT",   "SIZING DOWN",     "0xE74C3C"),
 ("10", None,        None,              None),
]
stock   = sorted(glob.glob(os.path.join(NORM,"s*.mp4")))
cards   = sorted(glob.glob(os.path.join(NORM,"c*.mp4")))
openers = sorted(glob.glob(os.path.join(NORM,"o*.mp4")))
print(f"pools  stock={len(stock)} cards={len(cards)} opener={len(openers)}")

GAP = 0.35
segs, marks, t = [], [], 0.0
si = 0
for idx,(n, chip, label, col) in enumerate(ITEMS):
    d = dur(os.path.join(VO, f"vo_{n}.mp3"))
    start = t
    # the item's own card anchors it; stock supplies the movement
    if idx == 0:        pool = [openers[0], stock[0], openers[1], stock[1], stock[2]]  # o00 = standing full-length, NOT the rear macro
    elif idx == 10:     pool = [openers[3], cards[0], openers[4]]
    else:
        c = cards[(idx-1) % len(cards)]
        pool = [stock[si % len(stock)], c, stock[(si+1) % len(stock)]]
        si += 2
    ncuts = max(2, min(6, round((d + GAP) / 1.5)))
    pool = (pool * 3)[:ncuts]
    each = (d + GAP) / ncuts    # cover the inter-item gap too, or the tail goes black
    for p in pool:
        segs.append((p, each))
    marks.append((start, start + d, chip, label, col))
    t += d + GAP
total = round(t, 2)
print(f"cuts={len(segs)}  avg={sum(s[1] for s in segs)/len(segs):.2f}s  total={total}s")

# cut each segment from a random in-point, then concat
tmp = os.path.join(NORM, "_seg"); os.makedirs(tmp, exist_ok=True)
lst = os.path.join(tmp, "list.txt")
with open(lst, "w", encoding="utf-8") as fh:
    for i,(p,d) in enumerate(segs):
        sd = dur(p); ss = max(0.0, min(sd - d - 0.05, random.uniform(0, max(0.01, sd - d))))
        o = os.path.join(tmp, f"g{i:03d}.mp4")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ss:.2f}","-t",f"{d:.2f}","-i",p,
                        "-vf",f"fps={FPS},scale={W}:{H},setsar=1","-an","-c:v","libx264",
                        "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",o], check=True)
        fh.write(f"file '{o}'\n")
base = os.path.join(NORM, "_base.mp4")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",base], check=True)

# kinetic overlays: chip + label punched in for each item
draws = []
for (s,e,chip,label,col) in marks:
    if not chip: continue
    hold = f"between(t,{s:.2f},{min(e, s+2.6):.2f})"
    draws.append(f"drawtext=fontfile='{FONT}':text='{chip}':fontsize=96:fontcolor=white:"
                 f"box=1:boxcolor={col}@0.95:boxborderw=26:x=(w-text_w)/2:y=h*0.10:enable='{hold}'")
    draws.append(f"drawtext=fontfile='{FONT}':text='{label}':fontsize=58:fontcolor=white:"
                 f"borderw=5:bordercolor=black@0.85:x=(w-text_w)/2:y=h*0.10+150:enable='{hold}'")
hook = marks[0]
draws.insert(0, f"drawtext=fontfile='{FONT}':text='ONLY 3 ARE WORTH PAYING FOR':fontsize=62:"
                f"fontcolor=white:borderw=6:bordercolor=black@0.9:x=(w-text_w)/2:y=h*0.80:"
                f"enable='between(t,0.6,{hook[1]:.2f})'")
cta = marks[-1]
draws.append(f"drawtext=fontfile='{FONT}':text='LINK BELOW':fontsize=84:fontcolor=white:"
             f"box=1:boxcolor=0x1A1A1A@0.9:boxborderw=24:x=(w-text_w)/2:y=h*0.78:"
             f"enable='between(t,{cta[0]:.2f},{total:.2f})'")
vf = ",".join(draws)

ins, fc, labs = ["-i", base], [], []
for i,(s,e,_,_,_) in enumerate(marks):
    ins += ["-i", os.path.join(VO, f"vo_{ITEMS[i][0]}.mp3")]
    ms = int(s*1000); fc.append(f"[{i+1}:a]adelay={ms}|{ms}[a{i}]"); labs.append(f"[a{i}]")
fc.append("".join(labs) + f"amix=inputs={len(marks)}:normalize=0:dropout_transition=0[mx]")
fc.append(f"[mx]apad=whole_dur={total},atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]")
fc.append(f"[0:v]{vf},trim=0:{total},setpts=PTS-STARTPTS[vout]")
subprocess.run(["ffmpeg","-v","error","-y"] + ins + ["-filter_complex",";".join(fc),
                "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","slow","-crf","18",
                "-pix_fmt","yuv420p","-profile:v","high","-level","4.1","-r",str(FPS),
                "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart", OUT], check=True)
print("built ->", OUT)
