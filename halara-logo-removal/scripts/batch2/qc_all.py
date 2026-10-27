"""One row of paint-position crops per video, so all 20 paint lists can be judged together."""
import os, json, csv, subprocess
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__))
rows=list(csv.DictReader(open(os.path.join(HERE,"halara_top600.tsv"),encoding="utf-8"),delimiter="\t"))[:20]
CROP, N = 76, 14
out=[]
for r in rows:
    vid=r["video_id"]; rank=int(r["rank"])
    tj=os.path.join(HERE,"work","tracks",f"track9_{vid}.json")
    src=os.path.join(HERE,"videos",vid+".mp4")
    lab=np.zeros((CROP,150,3),np.uint8)
    cv2.putText(lab,f"#{rank}",(4,26),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)
    cv2.putText(lab,vid[-7:],(4,50),cv2.FONT_HERSHEY_SIMPLEX,0.42,(200,200,200),1)
    if not os.path.exists(tj):
        out.append(np.hstack([lab]+[np.zeros((CROP,CROP,3),np.uint8)]*N)); continue
    det={int(k):(v if isinstance(v,list) else [v]) for k,v in json.load(open(tj)).items()}
    if not det:
        cv2.putText(lab,"no det",(4,70),cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,160,255),1)
        out.append(np.hstack([lab]+[np.zeros((CROP,CROP,3),np.uint8)]*N)); continue
    s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
        "stream=width,height","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
    w,h=int(s["width"]),int(s["height"])
    ks=sorted(det); step=max(1,len(ks)//N); want={ks[i] for i in range(0,len(ks),step)}
    p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],
                       stdout=subprocess.PIPE,bufsize=w*h*3*8)
    n=w*h*3;i=0;cr=[]
    while len(cr)<N:
        b=p.stdout.read(n)
        if len(b)<n: break
        if i in want:
            f=np.frombuffer(b,np.uint8).reshape(h,w,3)
            d=det[i][0]; cx,cy=d["x"],d["y"]
            y0,y1=max(0,cy-24),min(h,cy+24); x0,x1=max(0,cx-24),min(w,cx+24)
            c=f[y0:y1,x0:x1]
            if c.size: cr.append(cv2.resize(c,(CROP,CROP),interpolation=cv2.INTER_NEAREST))
        i+=1
    p.stdout.close(); p.kill()
    while len(cr)<N: cr.append(np.zeros((CROP,CROP,3),np.uint8))
    out.append(np.hstack([lab]+cr))
cv2.imwrite(os.path.join(HERE,"work","qc","ALL20.png"), np.vstack(out))
print("rows:",len(out))
