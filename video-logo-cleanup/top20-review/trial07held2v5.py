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

D = Path(__file__).parent
positions = {int(n):p for n,p in json.loads((D/'07-held2-dense-proposals.json').read_text()).items()}
boxes={}
for name in ('07-track-proposals.json','07-held-extra-proposals.json'):
    for row in json.loads((D/name).read_text()):
        if 2285<=row[0]<=2482: boxes[row[0]]=row[3:5]
bkeys=np.array(sorted(boxes));bsizes=np.array([boxes[n] for n in bkeys])
keys=np.array(sorted(positions));centers=np.array([positions[n] for n in keys])
c = cv2.VideoCapture(str(D/'07-input-frozen.mp4'))
c.set(cv2.CAP_PROP_POS_FRAMES, 2275)
items, records = [], {}
for n in range(2275,2486):
    ok, f = c.read()
    assert ok
    cx,cy = [int(round(np.interp(n,keys,centers[:,j]))) for j in range(2)]
    edited = f.copy()
    mask = np.zeros(f.shape[:2],np.uint8)
    # Only mapped visibility; remaining boundary frames are review-only.
    if (2285 <= n <= 2398 or 2400 <= n <= 2418 or 2427 <= n <= 2449 or 2458 <= n <= 2482):
        x,y = max(0,cx-40),max(0,cy-40)
        g = cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        bg = cv2.medianBlur(g,61)
        local = ((g[y:y+81,x:x+81].astype(float)-bg[y:y+81,x:x+81])>10).astype(np.uint8)*255
        patch=f[y:y+81,x:x+81].astype(float)
        local[(patch[:,:,0]/(patch[:,:,1]+1))<.75]=0
        yy,xx=np.indices(local.shape);local[((xx+x-cx)**2+(yy+y-cy)**2)>40**2]=0
        rx=max(9,float(np.interp(n,bkeys,bsizes[:,0]))/2+5)
        ry=max(8,float(np.interp(n,bkeys,bsizes[:,1]))/2+5)
        local[(abs(xx+x-cx)>rx)|(abs(yy+y-cy)>ry)]=0
        pts=cv2.findNonZero(local)
        if pts is not None:
            hull=cv2.convexHull(pts);local[:]=0;cv2.fillConvexPoly(local,hull,255)
        local = cv2.dilate(local,np.ones((7,7),np.uint8))
        mask[y:y+81,x:x+81] = local
        edited = harmonic(f,mask)
        if 2427 <= n <= 2446 or 2462 <= n <= 2474:
            # Interpolate on each cloth row instead of pulling a fold from above.
            fill=f.astype(np.float32).copy()
            for row in np.flatnonzero(mask.any(axis=1)):
                cols=np.flatnonzero(mask[row]); a=int(cols[0])-3;b=int(cols[-1])+3
                left=f[row,max(0,a-2):a+1].mean(axis=0)
                right=f[row,b:b+3].mean(axis=0)
                if 2462 <= n <= 2474:
                    # Right side borders exposed skin: use the verified cloth side.
                    right=left
                for col in cols:
                    t=(col-a)/(b-a);fill[row,col]=(1-t)*left+t*right
            alpha=cv2.GaussianBlur(mask.astype(np.float32)/255,(3,3),.6)[:,:,None]
            edited=np.clip(f*(1-alpha)+fill*alpha,0,255).astype(np.uint8)
        records[n] = {'center':[cx,cy], 'mask_pixels':int(np.count_nonzero(mask))}
        cv2.imwrite(str(D/f'07-held2-v5-{n}.png'),edited)
    # Large crops include shirt/hand and any missed nearby portions.
    x,y = max(0,cx-45),cy-40
    pair = np.hstack((f[y:y+80,x:x+90],edited[y:y+80,x:x+90]))
    items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((360,160))))
c.release()
for st in range(0,len(items),24):
    sheet = Image.new('RGB',(1440,1080)); draw=ImageDraw.Draw(sheet)
    for k,(n,im) in enumerate(items[st:st+24]):
        x,y=k%4*360,k//4*180
        sheet.paste(im,(x,y));draw.text((x,y+160),f'{n} source / trial',fill='white')
    sheet.save(D/f'07-held2-v5-sheet-{st}.jpg',quality=97)
(D/'07-held2-v5-masks.json').write_text(json.dumps(records,indent=2))
print(f'{len(records)} candidate repairs; {len(items)} comparison crops. Not accepted.')




