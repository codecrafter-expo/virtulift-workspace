import subprocess, os, sys, glob, random
SRC, CARDS, OPENER, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 24

def run(a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# stock: 16:9 -> 9:16 centre crop with a slow push-in so static frames still move
n = 0
for f in sorted(glob.glob(os.path.join(SRC, "*.mp4"))):
    dst = os.path.join(OUT, f"s{n:02d}.mp4")
    vf = (f"scale=-2:{H},crop={W}:{H}:(iw-{W})/2:0,"
          f"zoompan=z='min(zoom+0.0012,1.18)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},"
          f"eq=saturation=1.12:contrast=1.05")
    try:
        run(["ffmpeg","-v","error","-y","-i",f,"-t","6","-vf",vf,"-an",
             "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst])
        n += 1
    except Exception as e:
        print("  fail", os.path.basename(f), str(e)[:60])
print(f"stock normalised: {n}")

# cards: square on a blurred bed of themselves, with a gentle push-in
c = 0
for f in sorted(glob.glob(os.path.join(CARDS, "card_*.png"))):
    dst = os.path.join(OUT, f"c{c:02d}.mp4")
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.12[bg];"
          f"[0:v]scale={W-120}:-1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
          f"zoompan=z='min(zoom+0.0015,1.14)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")
    run(["ffmpeg","-v","error","-y","-loop","1","-t","3","-i",f,"-filter_complex",fc,
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst])
    c += 1
print(f"cards normalised: {c}")

# opener: the owned garment footage, split into usable beats
o = 0
for (ss, t) in [(0.0,2.5),(3.2,2.5),(6.0,2.5),(9.3,2.5),(11.0,2.0)]:
    dst = os.path.join(OUT, f"o{o:02d}.mp4")
    run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(t),"-i",OPENER,
         "-vf",f"scale={W}:{H},fps={FPS},eq=saturation=1.08","-an",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",dst])
    o += 1
print(f"opener beats: {o}")
