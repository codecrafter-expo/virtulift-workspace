"""Unaccepted rear-logo repair trial; explicit occlusion gates, review every crop."""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

def harmonic(f, mask):
    ys,xs=np.nonzero(mask)
    if not len(ys): return f.copy()
    ids=np.full(mask.shape,-1,np.int32);ids[ys,xs]=np.arange(len(ys))
    A=lil_matrix((len(ys),len(ys)),dtype=float); b=np.zeros((len(ys),3))
    for i,(y,x) in enumerate(zip(ys,xs)):
        A[i,i]=4
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            j=ids[y+dy,x+dx]
            if j>=0: A[i,j]=-1
            else: b[i]+=f[y+dy,x+dx]
    out=f.copy();out[ys,xs]=np.clip(spsolve(A.tocsr(),b),0,255).astype(np.uint8)
    return out


D=Path(__file__).parent
pts={int(n):xy for n,xy in json.loads((D/'07-held1-dense-proposals.json').read_text()).items()}
pts.update({1492:[208,738],1496:[186,628],1508:[300,380],1511:[276,372],1540:[300,464],1560:[286,500],1561:[284,500],1562:[282,480],1563:[282,456]})
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));c.set(1,1460);items=[];records={}
for n in range(1460,1581):
    ok,f=c.read();assert ok;cx,cy=np.round(pts[n]).astype(int);edited=f.copy()
    valid=1471<=n<=1490 or 1565<=n<=1574
    if valid:
        rx,ry=(12,10) if n<1491 else (11,8)
        mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(cx,cy),(rx,ry),0,0,360,255,-1)
        if n<=1476:
            edited=harmonic(f,mask)
        else:
            # Aligned nearby fabric; do not pull skin across the neckline.
            dx,dy=(25,-15) if n<1491 else (-25,-8)
            donor=np.roll(np.roll(f,-dy,axis=0),-dx,axis=1).astype(float)
            alpha=cv2.GaussianBlur(mask,(3,3),.65).astype(float)/255
            edited=np.clip(f*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
        cv2.imwrite(str(D/f'07-held1-v4-{n}.png'),edited);records[n]={'center':[int(cx),int(cy)],'radii':[rx,ry]}
    x=max(0,cx-60);y=max(0,cy-60)
    pair=np.hstack((f[y:y+120,x:x+120],edited[y:y+120,x:x+120]))
    items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((360,180))))
c.release()
for st in range(0,len(items),24):
    im=Image.new('RGB',(1440,1200));dr=ImageDraw.Draw(im)
    for k,(n,tile) in enumerate(items[st:st+24]):
        x=k%4*360;y=k//4*200;im.paste(tile,(x,y));dr.text((x,y+180),str(n),fill='white')
    im.save(D/f'07-held1-v4-sheet-{st}.jpg',quality=97)
(D/'07-held1-v4-masks.json').write_text(json.dumps(records,indent=2))
print(len(records),'candidate repairs; remaining tracking gaps not edited')
