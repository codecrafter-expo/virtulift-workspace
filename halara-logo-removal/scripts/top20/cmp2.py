"""Compare a source frame against the render frame it became, when a cut earlier
in the file has shifted the numbering."""
import sys, json, subprocess
import numpy as np, cv2
src, ren, outp = sys.argv[1], sys.argv[2], sys.argv[3]
pts = json.loads(sys.argv[4])      # [[srcframe, renframe, x, y, label], ...]
CROP, Z = 120, 4

def grab(path, frames):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",path],
        capture_output=True,text=True).stdout)["streams"][0]
    w,h = int(s["width"]), int(s["height"])
    want=set(frames); got={}
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                        stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3; i=0; mx=max(want)
    while i<=mx:
        b=pr.stdout.read(n)
        if len(b)<n: break
        if i in want: got[i]=np.frombuffer(b,np.uint8).reshape(h,w,3).copy()
        i+=1
    pr.stdout.close(); pr.wait()
    return got,w,h

A,w,h = grab(src,[p[0] for p in pts])
B,_,_ = grab(ren,[p[1] for p in pts])
def crop(img,x,y):
    if img is None: return np.zeros((CROP*Z,CROP*Z,3),np.uint8)
    x0,y0=max(0,min(w-CROP,x-CROP//2)),max(0,min(h-CROP,y-CROP//2))
    return cv2.resize(img[y0:y0+CROP,x0:x0+CROP],(CROP*Z,CROP*Z),interpolation=cv2.INTER_NEAREST)
rows=[]
for sf,rf,x,y,lab in pts:
    pair=np.hstack([crop(A.get(sf),x,y), np.full((CROP*Z,6,3),(0,255,255),np.uint8), crop(B.get(rf),x,y)])
    cv2.putText(pair,f"src f{sf} | render f{rf}  ({x},{y}) {lab}",(8,26),
                cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)
    rows.append(pair)
cv2.imwrite(outp,np.vstack(rows)); print("wrote",outp)
