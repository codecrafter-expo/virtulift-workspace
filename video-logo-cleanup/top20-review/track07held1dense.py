"""Fill gaps from nearby inspected glyph seeds; every result is a proposal."""
import cv2,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
rows=json.loads((D/'07-track-proposals.json').read_text())+json.loads((D/'07-held-extra-proposals.json').read_text())
known={r[0]:[r[1]+r[3]/2,r[2]+r[4]/2] for r in rows if 1460<=r[0]<=1580}
known.update({1493:[190,703],1506:[343,407],1541:[300,437],1568:[299,447],1571:[291,454],1574:[280,453]})
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));c.set(1,1460);frames={}
for n in range(1460,1581):
 ok,f=c.read();assert ok;frames[n]=f
c.release();gray={n:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for n,f in frames.items()}
centers={};items=[]
for n in frames:
 seed=min(known,key=lambda s:abs(s-n));p=np.float32(known[seed]).reshape(1,1,2);direction=1 if n>=seed else -1
 for j in range(seed+direction,n+direction,direction):
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[j-direction],gray[j],p,None,winSize=(31,31),maxLevel=4)
  if not st[0,0]:break
  p=q
 x,y=np.round(p[0,0]).astype(int);centers[n]=p[0,0].tolist()
 x0=max(0,min(560,x-80));y0=max(0,min(1160,y-60))
 im=frames[n][y0:y0+120,x0:x0+160].copy();cv2.circle(im,(x-x0,y-y0),16,(0,0,255),1)
 items.append((n,Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((240,180))))
for st in range(0,len(items),30):
 s=Image.new('RGB',(1440,1000));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+30]):s.paste(im,(k%6*240,k//6*200));d.text((k%6*240,k//6*200+180),str(n),fill='white')
 s.save(D/f'07-held1-dense-{st}.jpg',quality=97)
(D/'07-held1-dense-proposals.json').write_text(json.dumps(centers,indent=2))
print(len(centers),'proposals, not repair masks')
