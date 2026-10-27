"""Crop each video at the positions the tracker intends to paint, so over-painting
is visible before any render happens."""
import sys, os, json, subprocess
import numpy as np, cv2
vid, src, tj, out = sys.argv[1:5]
every = int(sys.argv[5]) if len(sys.argv) > 5 else 9
s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
w,h=int(s["width"]),int(s["height"])
raw=json.load(open(tj))
det={int(k):(v if isinstance(v,list) else [v]) for k,v in raw.items()}
sel=sorted(det)[::every][:96]
want=set(sel)
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],
                   stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3;i=0;crops=[]
while True:
    b=p.stdout.read(n)
    if len(b)<n: break
    if i in want:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3)
        for d in det[i][:3]:
            cx,cy=d["x"],d["y"]
            y0,y1=max(0,cy-26),min(h,cy+26); x0,x1=max(0,cx-26),min(w,cx+26)
            c=cv2.resize(f[y0:y1,x0:x1],(84,84),interpolation=cv2.INTER_NEAREST)
            cv2.putText(c,str(i),(2,11),cv2.FONT_HERSHEY_SIMPLEX,0.3,(0,255,0),1)
            crops.append(c)
    i+=1
p.stdout.close();p.wait()
if crops:
    cols=16; rows=(len(crops)+cols-1)//cols
    sh=np.zeros((rows*84,cols*84,3),np.uint8)
    for j,c in enumerate(crops):
        r,cc=divmod(j,cols); sh[r*84:(r+1)*84,cc*84:(cc+1)*84]=c
    cv2.imwrite(out,sh)
print(vid,"painted_frames",len(det),"crops",len(crops))
