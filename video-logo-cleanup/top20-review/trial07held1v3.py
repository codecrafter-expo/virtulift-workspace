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
    valid=1468<=n<=1491 or 1493<=n<=1495 or 1497<=n<=1507 or 1523<=n<=1538 or n==1541 or 1565<=n<=1574
    valid=valid or n in (1492,1496,1508,1511,1540,1560,1561,1562,1563)
    if valid:
        rx,ry=(25,25)
        if 1471<=n<=1490:rx,ry=(20,15)
        if 1493<=n<=1495 or 1503<=n<=1507 or n in (1538,1541):rx,ry=(20,34)
        if 1523<=n<=1537:rx,ry=(13,8)
        if 1565<=n<=1574:rx,ry=(16,12)
        mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(cx,cy),(rx,ry),0,0,360,255,-1)
        if not 1523<=n<=1537:
            g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);bg=cv2.medianBlur(g,61)
            x0=max(0,cx-42);y0=max(0,cy-42);local=((g[y0:y0+85,x0:x0+85].astype(float)-bg[y0:y0+85,x0:x0+85])>8)&(g[y0:y0+85,x0:x0+85]>45)
            roi=f[y0:y0+85,x0:x0+85].astype(float)
            if n>=1560:local &= roi[:,:,0]/(roi[:,:,1]+1)>.78
            yy,xx=np.indices(local.shape);radius=18 if n>=1560 else 40
            local &= ((xx+x0-cx)**2+(yy+y0-cy)**2)<radius**2
            local=local.astype(np.uint8)*255;points=cv2.findNonZero(local)
            if points is not None:
                hull=cv2.convexHull(points);local[:]=0;cv2.fillConvexPoly(local,hull,255)
            local=cv2.dilate(local,np.ones((3,3) if n>=1560 else (11,11),np.uint8))
            mask[:]=0;mask[y0:y0+85,x0:x0+85]=local
        edited=harmonic(f,mask)
        if 1523<=n<=1537:
            for row in np.flatnonzero(mask.any(axis=1)):
                cols=np.flatnonzero(mask[row]);a=int(cols[0])-3;b=int(cols[-1])+3
                for col in cols:
                    t=(col-a)/(b-a);edited[row,col]=np.clip((1-t)*f[row,a].astype(float)+t*f[row,b],0,255)
        cv2.imwrite(str(D/f'07-held1-v3-{n}.png'),edited);records[n]={'center':[int(cx),int(cy)],'radii':[rx,ry]}
    x=max(0,cx-60);y=max(0,cy-60)
    pair=np.hstack((f[y:y+120,x:x+120],edited[y:y+120,x:x+120]))
    items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((360,180))))
c.release()
for st in range(0,len(items),24):
    im=Image.new('RGB',(1440,1200));dr=ImageDraw.Draw(im)
    for k,(n,tile) in enumerate(items[st:st+24]):
        x=k%4*360;y=k//4*200;im.paste(tile,(x,y));dr.text((x,y+180),str(n),fill='white')
    im.save(D/f'07-held1-v3-sheet-{st}.jpg',quality=97)
(D/'07-held1-v3-masks.json').write_text(json.dumps(records,indent=2))
print(len(records),'candidate repairs; remaining tracking gaps not edited')
