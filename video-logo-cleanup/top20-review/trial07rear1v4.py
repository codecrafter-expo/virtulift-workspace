"""Unaccepted rear-logo repair trial; explicit occlusion gates, review every crop."""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

D = Path(__file__).parent
positions = {int(n):p for n,p in json.loads((D/'07-rear1-dense-v2-proposals.json').read_text()).items()}
keys=np.array(sorted(positions));centers=np.array([positions[n] for n in keys])
c = cv2.VideoCapture(str(D/'07-input-frozen.mp4'))
c.set(cv2.CAP_PROP_POS_FRAMES, 4870)
items, records = [], {}
for n in range(4870,5121):
    ok, f = c.read()
    assert ok
    cx,cy = [int(round(np.interp(n,keys,centers[:,j]))) for j in range(2)]
    edited = f.copy()
    mask = np.zeros(f.shape[:2],np.uint8)
    # Only mapped visibility; remaining boundary frames are review-only.
    if n == 4879 or 5010 <= n <= 5023 or 5038 <= n <= 5055 or 5100 <= n <= 5110:
        x,y = cx-12,cy-12
        g = cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        bg = cv2.medianBlur(g,25)
        local = ((g[y:y+25,x:x+25].astype(float)-bg[y:y+25,x:x+25])>6).astype(np.uint8)*255
        local = cv2.dilate(local,np.ones((3,3),np.uint8))
        mask[y:y+25,x:x+25] = local
        # Reconstruct each marked row from unmarked neighboring fabric/hem.
        donor=f.copy().astype(float)
        xa,xb=cx-16,cx+16
        edge=[]
        for xx in [xa,xb]:
            profile=g[cy-28:cy+16,xx-2:xx+3].mean(axis=1)
            smooth=np.convolve(profile,[.25,.5,.25],mode='same')
            edge.append(cy-28+int(np.argmin(np.diff(smooth)[3:-3]))+3)
        for xx in range(xa,xb+1):
            t=(xx-xa)/(xb-xa);ey=edge[0]*(1-t)+edge[1]*t
            for yy in range(y,y+25):
                yl=int(round(yy+edge[0]-ey));yr=int(round(yy+edge[1]-ey))
                donor[yy,xx]=f[yl,xa].astype(float)*(1-t)+f[yr,xb].astype(float)*t
        alpha=cv2.GaussianBlur(mask,(3,3),.65).astype(float)/255
        edited=np.clip(f*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
        records[n] = {'center':[cx,cy], 'mask_pixels':int(np.count_nonzero(mask))}
        cv2.imwrite(str(D/f'07-rear1-v4-{n}.png'),edited)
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
    sheet.save(D/f'07-rear1-v4-sheet-{st}.jpg',quality=97)
(D/'07-rear1-v4-masks.json').write_text(json.dumps(records,indent=2))
print(f'{len(records)} candidate repairs; {len(items)} comparison crops. Not accepted.')
