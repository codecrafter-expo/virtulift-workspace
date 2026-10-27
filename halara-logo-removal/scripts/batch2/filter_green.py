"""Keep only the detections that sit on Halara's mint-green packaging.
Every real mark in this video is white-on-mint; leopard print, skin and hair are not."""
import json, subprocess, sys, os
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__))
vid="7602366880669617438"
src=os.path.join(HERE,"videos",vid+".mp4")
tj=os.path.join(HERE,"work","tracks2",f"wave_{vid}.json")
det={int(k):(v if isinstance(v,list) else [v]) for k,v in json.load(open(tj)).items()}
s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
w,h=int(s["width"]),int(s["height"])
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],
                   stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3; i=0; keep={}; tot=0; kept=0
while True:
    b=p.stdout.read(n)
    if len(b)<n: break
    if i in det:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3)
        hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        good=[]
        for d in det[i]:
            tot+=1
            cx,cy=d["x"],d["y"]; R=26
            y0,y1=max(0,cy-R),min(h,cy+R); x0,x1=max(0,cx-R),min(w,cx+R)
            win=hsv[y0:y1,x0:x1]
            if win.size==0: continue
            H,S,V=win[:,:,0].astype(float),win[:,:,1].astype(float),win[:,:,2].astype(float)
            mint=((H>=45)&(H<=105)&(S>=18)&(S<=170)&(V>=70)).mean()
            if mint>=0.15: good.append(d); kept+=1
        if good: keep[str(i)]=good
    i+=1
p.stdout.close(); p.wait()
json.dump(keep,open(os.path.join(HERE,"work","tracks2",f"waveGreen_{vid}.json"),"w"))
print(f"spots {tot} -> kept {kept} on mint packaging; frames {len(det)} -> {len(keep)}")
