"""Unaccepted rear-logo repair trial; explicit occlusion gates, review every crop."""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

D = Path(__file__).parent
positions={int(n):xy for n,xy in json.loads((D/'07-rear1-dense-v2-proposals.json').read_text()).items()}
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
        x,y = cx-9,cy-7
        g = cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        bg = cv2.medianBlur(g,15)
        local = ((g[y:y+15,x:x+19].astype(float)-bg[y:y+15,x:x+19])>6).astype(np.uint8)*255
        local = cv2.dilate(local,np.ones((3,3),np.uint8))
        mask[y:y+15,x:x+19] = local
        edited = cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
        records[n] = {'center':[cx,cy], 'mask_pixels':int(np.count_nonzero(mask))}
        cv2.imwrite(str(D/f'07-rear1-trial-{n}.png'),edited)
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
    sheet.save(D/f'07-rear1-trial-sheet-{st}.jpg',quality=97)
(D/'07-rear1-trial-masks.json').write_text(json.dumps(records,indent=2))
print(f'{len(records)} candidate repairs; {len(items)} comparison crops. Not accepted.')
