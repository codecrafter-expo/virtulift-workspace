"""Re-scan the RENDERED outputs for any surviving Halara text. Any hit is a miss."""
import os, re, json, glob, subprocess, time
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.environ["OUTDIR"]
ocr=RapidOCR(); NEED=["halara","halar","alara"]
# the five that carried on-screen brand text before editing
TARGETS=["7579050132944014605","7549302586478791966","7663103314921327903",
         "7602366880669617438","7533800861458320695"]
def probe(p):
    out=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
        "stream=width,height","-of","json",p],capture_output=True,text=True).stdout
    if not out.strip(): return None,None
    s=json.loads(out)["streams"][0]
    return int(s["width"]),int(s["height"])
res={}
for f in sorted(glob.glob(os.path.join(OUT,"*.mp4"))):
    vid=os.path.basename(f).split("_")[1]
    if vid not in TARGETS: continue
    w,h=probe(f)
    if w is None: print("SKIP (unreadable)",vid,flush=True); continue
    t0=time.time()
    p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-f","rawvideo","-pix_fmt","bgr24","-"],
        stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3;i=0;hits=[]
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        if i%6==0:
            fr=np.frombuffer(b,np.uint8).reshape(h,w,3)
            for tag,img in (("fwd",fr),("mir",cv2.flip(fr,1))):
                try: r,_=ocr(img)
                except Exception: r=None
                if not r: continue
                for box,txt,conf in r:
                    low=re.sub(r"[^a-z]","",str(txt).lower())
                    if conf<0.45 or len(low)<4: continue
                    if any(nd in low for nd in NEED):
                        hits.append({"f":i,"orient":tag,"text":str(txt)[:30],"conf":round(float(conf),2)})
        i+=1
    p.stdout.close(); p.wait()
    res[vid]={"frames":i,"hits":hits,"secs":round(time.time()-t0,1)}
    print(f"{vid} frames={i} SURVIVING_TEXT={len(hits)} ({res[vid]['secs']}s)",flush=True)
    for hh in hits[:6]: print("   ",hh,flush=True)
json.dump(res,open(os.path.join(HERE,"work","verify_text.json"),"w"),indent=1)
print("\nTOTAL surviving brand-text hits:", sum(len(v["hits"]) for v in res.values()))
