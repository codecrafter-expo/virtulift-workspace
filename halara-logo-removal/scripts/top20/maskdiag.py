"""original | what the rule selects | result - so a threshold is tuned by looking."""
import sys, json, subprocess, os
import numpy as np, cv2

vid, outp = sys.argv[1], sys.argv[2]
frames = json.loads(sys.argv[3])
tag = json.load(open(sys.argv[4]))
ocr = json.load(open(sys.argv[5]))["hits"]
H_LO, H_HI, S_MIN = 33, 92, 46

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w,h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3; i=0; rows=[]; W=set(frames); mx=max(frames)
while i<=mx:
    b=pr.stdout.read(n)
    if len(b)<n: break
    if i in W:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3)
        boxes=[d["box"] for d in tag.get(str(i),[])]
        src="card"
        if not boxes and str(i) in ocr:
            boxes=[x["box"] for x in ocr[str(i)]]; src="ocr"
        if not boxes: i+=1; continue
        x0,y0,x1,y1=boxes[0]
        pad=int(max(x1-x0,y1-y0)*0.25)+8
        wx0,wy0=max(0,x0-pad),max(0,y0-pad); wx1,wy1=min(w,x1+pad),min(h,y1+pad)
        sub=f[wy0:wy1,wx0:wx1]
        hsv=cv2.cvtColor(sub,cv2.COLOR_BGR2HSV)
        H,S,V=hsv[:,:,0],hsv[:,:,1],hsv[:,:,2]
        green=(H>=H_LO)&(H<=H_HI)&(S>=S_MIN)
        wn=(V.astype(np.float32)*(255.0-S.astype(np.float32))/255.0)
        if green.sum()>=0.06*green.size:
            card=cv2.morphologyEx(green.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
            src2="card"
        else:
            # blown-out card: no green left to find, so take the located box as
            # the card and let the top-hat do the separating anyway
            card=np.zeros(V.shape,np.uint8)
            card[max(0,y0-wy0):y1-wy0, max(0,x0-wx0):x1-wx0]=1
            src2="blown"
        # drop the rim: the card's lit edge is bright and unsaturated too, and
        # repairing it would eat the card's own outline
        inner=cv2.erode(card,np.ones((9,9),np.uint8),2).astype(bool)
        if inner.sum()<60:
            mark=np.zeros(V.shape,bool); lbl="no inner"
        else:
            ys,xs=np.where(inner)
            cw=max(1,xs.max()-xs.min()); ch=max(1,ys.max()-ys.min())
            k=int(np.clip(min(cw,ch)*0.30,13,35)) | 1
            op=cv2.morphologyEx(wn,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
            th=wn-op
            # Otsu is safe HERE, after the top-hat: the card's gradient is gone,
            # so the two classes it finds are printing and bare card rather than
            # the lit and shaded halves of the card.
            v=th[inner]
            t,_=cv2.threshold(np.uint8(np.clip(v,0,255)),0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
            # take a fraction of Otsu's level: Otsu splits stroke cores from
            # card, and the strokes' anti-aliased skirts sit below that split.
            # Leaving them behind is what keeps a word faintly readable.
            t=float(np.clip(t*0.62,6,42))
            mark=(th>t)&inner
            mark=cv2.dilate(mark.astype(np.uint8),np.ones((3,3),np.uint8),2).astype(bool)&cv2.dilate(inner.astype(np.uint8),np.ones((3,3),np.uint8),1).astype(bool)
            lbl=f"{src2} k={k} t={t:.0f}"
        pct=100.0*mark.sum()/mark.size
        vis=sub.copy(); vis[mark]=(0,0,255)
        C=sub.shape[1]
        sc=min(3.0, 560.0/max(1,C))
        def rs(a): return cv2.resize(a,(int(a.shape[1]*sc),int(a.shape[0]*sc)),interpolation=cv2.INTER_NEAREST)
        pair=np.hstack([rs(sub),np.full((int(sub.shape[0]*sc),5,3),(0,255,255),np.uint8),rs(vis)])
        cv2.putText(pair,f"f{i} [{src}] {lbl} mask={pct:.0f}%",(8,24),
                    cv2.FONT_HERSHEY_SIMPLEX,0.65,(0,255,255),2)
        rows.append(pair)
    i+=1
pr.stdout.close(); pr.wait()
Wm=max(r.shape[1] for r in rows)
rows=[np.pad(r,((0,0),(0,Wm-r.shape[1]),(0,0))) for r in rows]
cv2.imwrite(outp,np.vstack(rows)); print("wrote",outp,len(rows))
