"""Write named frames to PNG at full resolution, for measuring geometry by eye."""
import sys, json, subprocess, os
import numpy as np, cv2
vid, outdir = sys.argv[1], sys.argv[2]
want = set(json.loads(sys.argv[3]))
os.makedirs(outdir, exist_ok=True)
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w,h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3; i=0; mx=max(want)
while i<=mx:
    b=pr.stdout.read(n)
    if len(b)<n: break
    if i in want:
        cv2.imwrite(os.path.join(outdir, "f%04d.png"%i),
                    np.frombuffer(b,np.uint8).reshape(h,w,3))
    i+=1
pr.stdout.close(); pr.wait()
print("wrote", len(want), "frames to", outdir)
