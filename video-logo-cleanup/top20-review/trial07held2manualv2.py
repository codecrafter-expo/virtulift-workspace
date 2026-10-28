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
pts=json.loads((D/'07-held2-manual-rough.json').read_text())
radii={2277:(19,27),2399:(49,36),2419:(18,26),2420:(18,14),2421:(15,15),2422:(17,15),2423:(15,18),2424:(14,23),2425:(13,12),2426:(15,14),2450:(36,17),2456:(18,32),2457:(18,32)}
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));items=[];records={}
for n,(rx,ry) in radii.items():
    cx,cy=pts[str(n)];c.set(1,n);ok,f=c.read();assert ok
    mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(cx,cy),(rx,ry),-25 if n in (2456,2457) else 0,0,360,255,-1)
    edited=harmonic(f,mask)
    if n in (2420,2421,2424,2425,2426):
        for row in np.flatnonzero(mask.any(axis=1)):
            cols=np.flatnonzero(mask[row]);a=int(cols[0])-2;b=int(cols[-1])+2
            for col in cols:
                t=(col-a)/(b-a);edited[row,col]=np.clip((1-t)*f[row,a].astype(float)+t*f[row,b],0,255)
    cv2.imwrite(str(D/f'07-held2-manual-v2-{n}.png'),edited)
    pair=np.hstack((f[cy-60:cy+60,cx-60:cx+60],edited[cy-60:cy+60,cx-60:cx+60]))
    items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((480,240))))
    records[n]={'center':[cx,cy],'radii':[rx,ry],'rotation':-25 if n in (2456,2457) else 0}
c.release()
for st in range(0,len(items),8):
    im=Image.new('RGB',(960,1060));dr=ImageDraw.Draw(im)
    for k,(n,tile) in enumerate(items[st:st+8]):
        x=k%2*480;y=k//2*265;im.paste(tile,(x,y));dr.text((x,y+240),str(n),fill='white')
    im.save(D/f'07-held2-manual-v2-sheet-{st}.jpg',quality=97)
(D/'07-held2-manual-v2-masks.json').write_text(json.dumps(records,indent=2))
print('Manual 13-frame candidate, unverified;2455 still unmapped')
