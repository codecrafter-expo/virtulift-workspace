"""OCR every ~0.33s of each video, both orientations (B is mirrored), hunting brand text."""
import os, sys, json, subprocess, re
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

SD = os.path.dirname(os.path.abspath(__file__))
ocr = RapidOCR()
NEEDLES = ["halara","halar","alara","hal ara"]

def probe(p):
    s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
      "-show_entries","stream=width,height","-of","json",p],capture_output=True,text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"])

def run(name, path, step=10):
    w,h = probe(path)
    p=subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                       stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3; i=0; hits=[]; alltxt={}
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        if i % step == 0:
            f=np.frombuffer(b,np.uint8).reshape(h,w,3)
            for tag, img in (("fwd",f), ("mir",cv2.flip(f,1))):
                try: res,_ = ocr(img)
                except Exception: res=None
                if not res: continue
                for box,txt,conf in res:
                    t=txt.strip()
                    low=re.sub(r"[^a-z]","",t.lower())
                    if conf < 0.45 or len(low) < 4: continue
                    alltxt.setdefault(t,0); alltxt[t]+=1
                    if any(nd.replace(" ","") in low for nd in NEEDLES):
                        xs=[pt[0] for pt in box]; ys=[pt[1] for pt in box]
                        hits.append({"frame":i,"t":round(i/30.0,2),"orient":tag,"text":t,
                                     "conf":round(float(conf),2),
                                     "box":[int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))]})
        i+=1
    p.stdout.close(); p.wait()
    print(f"=== {name}: scanned {i} frames (every {step}) -> {len(hits)} brand hits")
    for hh in hits: print("   ", hh)
    json.dump({"hits":hits,"texts":alltxt}, open(os.path.join(SD,f"ocr_{name}.json"),"w"), indent=1)
    print(f"--- {name} other text seen:", sorted(alltxt, key=alltxt.get, reverse=True)[:25])

for nm in ["A","C","B"]:
    run(nm, os.path.join(SD,"src",f"{nm}.mp4"))
