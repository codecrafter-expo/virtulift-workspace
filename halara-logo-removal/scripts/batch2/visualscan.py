"""Per-video: OCR every Nth frame in both orientations (packaging is often mirrored)
and scan for Halara brand-green. Emits frame-accurate hit windows."""
import os, re, json, glob, subprocess, time
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE=os.path.dirname(os.path.abspath(__file__))
VID=os.path.join(HERE,"videos"); W=os.path.join(HERE,"work")
ocr=RapidOCR()
NEED=["halara","halar","alara"]

def probe(p):
    s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
        "stream=width,height,nb_frames","-of","json",p],capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]),int(s["height"])

def frames(p,w,h):
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],
        stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3; i=0
    while True:
        b=pr.stdout.read(n)
        if len(b)<n: break
        yield i, np.frombuffer(b,np.uint8).reshape(h,w,3); i+=1
    pr.stdout.close(); pr.wait()

STEP=10
out={}
for p in sorted(glob.glob(os.path.join(VID,"*.mp4"))):
    vid=os.path.splitext(os.path.basename(p))[0]
    w,h=probe(p); t0=time.time()
    text_hits=[]; green_hits=[]; n=0
    for i,f in frames(p,w,h):
        n=i
        hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        H,S,V=hsv[:,:,0],hsv[:,:,1],hsv[:,:,2]
        m=((H>=50)&(H<=95)&(S>=90)&(V>=40)&(V<=190)).astype(np.uint8)
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        nn,_,st,_=cv2.connectedComponentsWithStats(m,8)
        for j in range(1,nn):
            x,y,ww,hh,a=st[j]
            if a>=180 and ww>=10 and hh>=10:
                green_hits.append({"f":i,"x":int(x),"y":int(y),"w":int(ww),"h":int(hh),"a":int(a)}); break
        if i % STEP: continue
        for tag,img in (("fwd",f),("mir",cv2.flip(f,1))):
            try: res,_=ocr(img)
            except Exception: res=None
            if not res: continue
            for box,txt,conf in res:
                low=re.sub(r"[^a-z]","",str(txt).lower())
                if conf<0.45 or len(low)<4: continue
                if any(nd in low for nd in NEED):
                    xs=[q[0] for q in box]; ys=[q[1] for q in box]
                    text_hits.append({"f":i,"orient":tag,"text":str(txt)[:40],"conf":round(float(conf),2),
                                      "box":[int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))]})
    out[vid]={"w":w,"h":h,"frames":n+1,"text_hits":text_hits,"green_hits":green_hits,
              "secs":round(time.time()-t0,1)}
    tf=sorted({x["f"] for x in text_hits}); gf=sorted({x["f"] for x in green_hits})
    print(f"{vid} {w}x{h} frames={n+1} textHits={len(text_hits)} (frames {tf[:4]}{'...' if len(tf)>4 else ''}) "
          f"greenFrames={len(gf)} ({out[vid]['secs']}s)",flush=True)
json.dump(out,open(os.path.join(W,"visualscan.json"),"w"),indent=1)
print("\nDONE. videos with on-screen brand text:", sum(1 for v in out.values() if v["text_hits"]))
