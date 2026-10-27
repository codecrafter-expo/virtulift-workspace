"""Detect the white circular Halara roundel sewn on the garments in video 17.
It is a flat white disc ~24-52px across on plain fabric - a shape the glyph
tracker was never looking for."""
import json, subprocess, os, sys
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__))
vid=sys.argv[1]; src=os.path.join(HERE,"videos",vid+".mp4")
s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
w,h=int(s["width"]),int(s["height"])
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],
                   stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3;i=0;out={};tot=0
while True:
    b=p.stdout.read(n)
    if len(b)<n: break
    f=np.frombuffer(b,np.uint8).reshape(h,w,3)
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    H,S,V=hsv[:,:,0],hsv[:,:,1],hsv[:,:,2]
    white=((V>=150)&(S<=70)).astype(np.uint8)
    white=cv2.morphologyEx(white,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    white=cv2.morphologyEx(white,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    num,lab,st,cent=cv2.connectedComponentsWithStats(white,8)
    hits=[]
    for j in range(1,num):
        x,y,ww,hh,a=st[j]
        if not (380<=a<=2600): continue
        if ww<18 or hh<18 or ww>64 or hh>64: continue
        ar=ww/max(hh,1)
        if not (0.72<=ar<=1.38): continue                 # round, not a letter or highlight
        if a/float(ww*hh)<0.62: continue                  # solid disc
        cx,cy=int(round(cent[j][0])),int(round(cent[j][1]))
        # surroundings must be plain fabric, not another bright thing
        # The roundel sits on garments of every shade, so do NOT require a dark
        # surround - that silently rejected every one on tan and pink fabric.
        # Require instead that the disc be clearly brighter than what encircles it.
        R=int(max(ww,hh)*1.25)
        y0,y1=max(0,cy-R),min(h,cy+R); x0,x1=max(0,cx-R),min(w,cx+R)
        ring=V[y0:y1,x0:x1].astype(float)
        if ring.size==0: continue
        disc=float(np.mean(V[y:y+hh, x:x+ww]))
        if disc - float(np.mean(ring)) < 16: continue
        hits.append({"x":cx,"y":cy,"r":float(max(ww,hh)/2.0+3),"a":int(a)})
    if hits: out[str(i)]=hits; tot+=len(hits)
    i+=1
p.stdout.close(); p.wait()
json.dump(out,open(os.path.join(HERE,"work","tracks2",f"roundel_{vid}.json"),"w"))
print(f"frames={i} roundel_frames={len(out)} spots={tot}")
