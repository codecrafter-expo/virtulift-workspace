import sys, json, subprocess, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tagclean
vid, outp = sys.argv[1], sys.argv[2]
frames = json.loads(sys.argv[3])
tb = json.load(open(sys.argv[4]))
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w,h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE,bufsize=w*h*3*8)
rng=np.random.default_rng(7); n=w*h*3; i=0; rows=[]; W=set(frames); mx=max(frames)
while i<=mx:
    b=pr.stdout.read(n)
    if len(b)<n: break
    if i in W:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3).copy(); before=f.copy()
        e=tb.get(str(i))
        tot=tagclean.clean(f,e["card"],e.get("text"),rng) if e else 0
        ref=e["card"] if e else [w//2-90,h//2-90,w//2+90,h//2+90]
        cx,cy=(ref[0]+ref[2])//2,(ref[1]+ref[3])//2
        C=int(max(ref[2]-ref[0],ref[3]-ref[1])*1.6)+40
        x0,y0=max(0,min(w-C,cx-C//2)),max(0,min(h-C,cy-C//2))
        sc=min(3.0,470.0/max(1,C))
        rs=lambda a: cv2.resize(a,(int(C*sc),int(C*sc)),interpolation=cv2.INTER_NEAREST)
        pair=np.hstack([rs(before[y0:y0+C,x0:x0+C]),np.full((int(C*sc),5,3),(0,255,255),np.uint8),rs(f[y0:y0+C,x0:x0+C])])
        cv2.putText(pair,"f%d px=%d"%(i,tot),(8,24),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
        rows.append(pair)
    i+=1
pr.stdout.close(); pr.wait()
Wm=max(r.shape[1] for r in rows)
rows=[np.pad(r,((0,0),(0,Wm-r.shape[1]),(0,0))) for r in rows]
cv2.imwrite(outp,np.vstack(rows)); print("wrote",outp,len(rows))
