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
    if 4879 <= n <= 5110:
        # Tight glyph footprint and an interior cloth donor avoid shirt pixels.
        boundary=n == 4879 or 5010 <= n <= 5023 or 5038 <= n <= 5055 or 5100 <= n <= 5110
        cv2.ellipse(mask,(cx,cy),(8,5) if boundary else (11,8),0,0,360,255,-1)
        donor=np.roll(f,-18,axis=0).astype(float)
        alpha=cv2.GaussianBlur(mask,(3,3),.65).astype(float)/255
        # Estimate the local hem from cloth-facing edges on either side of the glyph.
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(float)
        edges=[]
        for xx in (cx-13,cx+13):
            profile=g[cy-18:cy+8,xx-1:xx+2].mean(axis=1)
            base=float(np.median(profile[-5:]))
            above=np.where(profile[:20]>base+18)[0]
            edges.append(cy-18+int(above[-1])+1 if len(above) else cy-10)
        for xx in range(cx-13,cx+14):
            ey=edges[0]+(edges[1]-edges[0])*(xx-(cx-13))/26
            alpha[:int(np.ceil(ey))-2,xx]=0
            t=(xx-(cx-13))/26
            for yy in range(cy-10,cy+11):
                yl=int(round(yy+edges[0]-ey))
                yr=int(round(yy+edges[1]-ey))
                donor[yy,xx]=f[yl,cx-13].astype(float)*(1-t)+f[yr,cx+13].astype(float)*t
        edited=np.clip(f*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
        records[n] = {'center':[cx,cy], 'mask_pixels':int(np.count_nonzero(mask))}
        cv2.imwrite(str(D/f'07-rear1-v10-{n}.png'),edited)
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
    sheet.save(D/f'07-rear1-v10-sheet-{st}.jpg',quality=97)
(D/'07-rear1-v10-masks.json').write_text(json.dumps(records,indent=2))
print(f'{len(records)} candidate repairs; {len(items)} comparison crops. Not accepted.')
