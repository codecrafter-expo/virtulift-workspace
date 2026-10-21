import subprocess, os, sys, glob
VIDS, PDP, FPC, CARDS, OPENER, OUT = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 24
def run(a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

n = 0
# UGC clips: mostly already 9:16; pad/crop to exact, mild grade
for f in sorted(glob.glob(os.path.join(VIDS, "*.mp4"))):
    dst = os.path.join(OUT, f"s{n:02d}.mp4")
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"fps={FPS},eq=saturation=1.08:contrast=1.03")
    try:
        run(["ffmpeg","-v","error","-y","-i",f,"-t","7","-vf",vf,"-an",
             "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst]); n += 1
    except Exception as e: print("  vid fail", os.path.basename(f), str(e)[:40])
print(f"ugc clips: {n}")

# owned stills -> motion. PDP gallery + Celeste statics both join the rotation.
m = n
for src in (PDP, FPC):
    for f in sorted(glob.glob(os.path.join(src, "*.*"))):
        if not f.lower().endswith((".png",".jpg",".jpeg",".webp")): continue
        dst = os.path.join(OUT, f"s{m:02d}.mp4")
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.10[bg];"
              f"[0:v]scale={W}:-1:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              f"zoompan=z='min(zoom+0.0016,1.16)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")
        try:
            run(["ffmpeg","-v","error","-y","-loop","1","-t","3","-i",f,"-filter_complex",fc,
                 "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst]); m += 1
        except Exception as e: print("  still fail", os.path.basename(f), str(e)[:40])
print(f"stills added: {m-n}  (rotation pool now {m})")

# the 9 product cards stay as per-item anchors
c = 0
for f in sorted(glob.glob(os.path.join(CARDS, "card_*.png"))):
    dst = os.path.join(OUT, f"c{c:02d}.mp4")
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.12[bg];"
          f"[0:v]scale={W-120}:-1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
          f"zoompan=z='min(zoom+0.0015,1.14)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")
    run(["ffmpeg","-v","error","-y","-loop","1","-t","3","-i",f,"-filter_complex",fc,
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst]); c += 1
print(f"cards: {c}")

o = 0
for (ss, t) in [(11.0,2.0),(3.2,2.5),(6.0,2.5),(9.3,2.5),(0.6,2.0)]:
    dst = os.path.join(OUT, f"o{o:02d}.mp4")
    run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(t),"-i",OPENER,
         "-vf",f"scale={W}:{H},fps={FPS},eq=saturation=1.06","-an",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst]); o += 1
print(f"opener beats: {o}")
