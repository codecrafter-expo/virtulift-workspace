import subprocess, numpy as np, cv2, sys
W,H=720,1280
SRC=r"C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/videos/7574625623411264798.mp4"
REN=r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders/top20/07_7574625623411264798_clean.mp4"
OUT=r"C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/work/z07"
FR=[1538,1539,1540,1541,1542,1543,1544]
def grab(p,fs):
    want=set(fs); got={}
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],
                        stdout=subprocess.PIPE,bufsize=W*H*3*8)
    n=W*H*3;i=0;mx=max(fs)
    while want and i<=mx:
        b=pr.stdout.read(n)
        if len(b)<n: break
        if i in want: got[i]=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); want.discard(i)
        i+=1
    pr.stdout.close(); pr.wait()
    return got
A=grab(SRC,FR); B=grab(REN,FR)
# numeric diff over a generous box around the claim
for f in FR:
    a,b=A.get(f),B.get(f)
    if a is None or b is None: print(f,"MISSING"); continue
    x0,y0,x1,y1=285-45,415-45,285+45,415+45
    da=a[y0:y1,x0:x1].astype(int); db=b[y0:y1,x0:x1].astype(int)
    d=np.abs(da-db)
    full=np.abs(a.astype(int)-b.astype(int))
    print(f"f{f} box maxdiff={d.max():3d} meandiff={d.mean():.3f} | WHOLE-FRAME maxdiff={full.max():3d} mean={full.mean():.4f} changedpx={(full.max(2)>8).sum()}")
# big zoom of the render + source, 40px box at 16x, with grid
Z=16; C=44
rows=[]
for f in [1540,1541,1542]:
    cells=[]
    for img,tag in ((A[f],"SRC"),(B[f],"REN")):
        c=img[415-C//2:415+C//2, 285-C//2:285+C//2]
        c=cv2.resize(c,(C*Z,C*Z),interpolation=cv2.INTER_NEAREST)
        # brightened copy to reveal structure
        br=cv2.convertScaleAbs(c,alpha=2.2,beta=0)
        cv2.putText(c,f"f{f} {tag}",(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
        cv2.putText(br,f"f{f} {tag} x2.2",(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
        cells += [c, np.full((C*Z,5,3),(0,255,255),np.uint8), br, np.full((C*Z,5,3),(0,255,255),np.uint8)]
    rows.append(np.hstack(cells[:-1]))
    rows.append(np.full((5,rows[-1].shape[1],3),(0,255,255),np.uint8))
cv2.imwrite(OUT+"/bigzoom.png",np.vstack(rows[:-1]))
print("wrote",OUT+"/bigzoom.png")
