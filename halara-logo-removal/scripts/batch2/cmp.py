"""Side-by-side source/render crops at named (frame, x, y) points, 4x zoomed."""
import sys, json, subprocess
import numpy as np, cv2

src, ren, outp = sys.argv[1], sys.argv[2], sys.argv[3]
pts = json.loads(sys.argv[4])          # [[frame,x,y,label], ...]
CROP, Z = 130, 3

def grab(path, frames):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",path],
        capture_output=True,text=True).stdout)["streams"][0]
    w,h = int(s["width"]), int(s["height"])
    want = set(frames); got = {}
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo",
                           "-pix_fmt","bgr24","-"], stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0
    while want:
        b = pr.stdout.read(n)
        if len(b) < n: break
        if i in want:
            got[i] = np.frombuffer(b,np.uint8).reshape(h,w,3).copy(); want.discard(i)
        i += 1
    pr.stdout.terminate() if False else None
    pr.stdout.close(); pr.wait()
    return got, w, h

fs = sorted({p[0] for p in pts})
A, w, h = grab(src, fs)
B, _, _ = grab(ren, fs)

def crop(img, x, y):
    if img is None: return np.zeros((CROP*Z,CROP*Z,3),np.uint8)
    x0,y0 = max(0,min(w-CROP,x-CROP//2)), max(0,min(h-CROP,y-CROP//2))
    c = img[y0:y0+CROP, x0:x0+CROP]
    return cv2.resize(c,(CROP*Z,CROP*Z),interpolation=cv2.INTER_NEAREST)

rows=[]
for f,x,y,lab in pts:
    a,b = crop(A.get(f),x,y), crop(B.get(f),x,y)
    pair = np.hstack([a, np.full((CROP*Z,6,3),(0,255,255),np.uint8), b])
    cv2.putText(pair, f"f{f} ({x},{y}) {lab}  SOURCE | RENDER", (8,24),
                cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
    rows.append(pair)
cv2.imwrite(outp, np.vstack(rows))
print("wrote", outp, "rows", len(rows))
