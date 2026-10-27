"""Whole frames, source beside output, for judging how the repair reads at
normal viewing size rather than at 10x."""
import sys, json, subprocess
import numpy as np, cv2
src, ren, outp = sys.argv[1], sys.argv[2], sys.argv[3]
pairs = json.loads(sys.argv[4])      # [[srcframe, renframe], ...]
SC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.34

def grab(path, frames):
    s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",path],
        capture_output=True,text=True).stdout)["streams"][0]
    w,h=int(s["width"]),int(s["height"])
    want=set(frames); got={}
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                        stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3;i=0;mx=max(want)
    while i<=mx:
        b=pr.stdout.read(n)
        if len(b)<n: break
        if i in want: got[i]=np.frombuffer(b,np.uint8).reshape(h,w,3).copy()
        i+=1
    pr.stdout.close(); pr.wait()
    return got,w,h

A,w,h=grab(src,[p[0] for p in pairs])
B,_,_=grab(ren,[p[1] for p in pairs])
cols=[]
for sf,rf in pairs:
    a=cv2.resize(A[sf],(int(w*SC),int(h*SC)),interpolation=cv2.INTER_AREA)
    b=cv2.resize(B[rf],(int(w*SC),int(h*SC)),interpolation=cv2.INTER_AREA)
    cv2.putText(a,"src %d"%sf,(5,18),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,255),1)
    cv2.putText(b,"out %d"%rf,(5,18),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,255),1)
    cols.append(np.vstack([a,np.full((4,a.shape[1],3),(0,255,255),np.uint8),b]))
cv2.imwrite(outp,np.hstack(cols)); print("wrote",outp)
