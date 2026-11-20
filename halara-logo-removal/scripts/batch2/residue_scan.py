"""Is any bright mark left on the track, in any of the three versions?"""
import json, numpy as np, cv2
log={int(k):v for k,v in json.load(open("work/paint_v3_log.json")).items()}
ks=sorted(log); xs=[log[k][0] for k in ks]; ys=[log[k][1] for k in ks]
def pos(f): return float(np.interp(f,ks,xs)), float(np.interp(f,ks,ys))

def scan(path, lo, hi):
    cap=cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES, lo)
    hits=[]
    for f in range(lo,hi+1):
        ok,fr=cap.read()
        if not ok: break
        cx,cy=pos(f)
        # doorway-free window, same as the fallback uses
        x0,y0=max(0,int(cx)-8), max(0,int(cy)-7)
        g=cv2.cvtColor(fr[y0:int(cy)+8, x0:int(cx)+5],cv2.COLOR_BGR2GRAY).astype(np.float32)
        if g.size==0: continue
        base=float(np.median(g)); mad=float(np.median(np.abs(g-base))) or 1.0
        m=(g>base+max(8.0,4.0*mad)).astype(np.uint8)
        n,lab,st,ce=cv2.connectedComponentsWithStats(m,8)
        for i in range(1,n):
            a=st[i,cv2.CC_STAT_AREA]
            if a<3 or st[i,cv2.CC_STAT_WIDTH]>8 or st[i,cv2.CC_STAT_HEIGHT]>8: continue
            d=((ce[i][0]+x0-cx)**2+(ce[i][1]+y0-cy)**2)**0.5
            if d<=4.0:
                pk=float(g[lab==i].max())
                hits.append((f,int(a),round(d,1),int(pk),int(base)))
    cap.release(); return hits

for p in ("videos/7579050132944014605.mp4","clean_final.mp4","clean_v2.mp4","clean_v3.mp4"):
    h=scan(p,2966,3034)
    lab={"videos/7579050132944014605.mp4":"ORIGINAL","clean_final.mp4":"v1 (delivered)",
         "clean_v2.mp4":"v2","clean_v3.mp4":"v3"}[p]
    print("%-16s marks still on the track: %d" % (lab, len(h)))
    if h: print("                 ", h[:14], "..." if len(h)>14 else "")
