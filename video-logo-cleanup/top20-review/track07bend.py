"""Full-height bend exposure locator, proposals require visual inspection."""
import cv2,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));c.set(1,5188);frames={}
for n in range(5188,5285):
 ok,f=c.read();assert ok;frames[n]=f
c.release();gray={n:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for n,f in frames.items()}
centers={5202:np.float32([309,994])}
for direction,end in [(-1,5187),(1,5285)]:
 p=centers[5202].reshape(1,1,2)
 for n in range(5202+direction,end,direction):
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[n-direction],gray[n],p,None,winSize=(21,21),maxLevel=3)
  if not st[0,0]:break
  centers[n]=q[0,0].copy();p=q
items=[]
for n,p in sorted(centers.items()):
 x,y=np.round(p).astype(int);im=frames[n][y-50:y+50,x-80:x+80].copy()
 cv2.circle(im,(80,50),10,(0,0,255),1)
 items.append((n,Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((320,200))))
for st in range(0,len(items),24):
 s=Image.new('RGB',(1280,1320));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+24]):s.paste(im,(k%4*320,k//4*220));d.text((k%4*320,k//4*220+200),str(n),fill='white')
 s.save(D/f'07-bend-track-{st}.jpg',quality=97)
(D/'07-bend-proposals.json').write_text(json.dumps({n:p.tolist() for n,p in centers.items()},indent=2))
print(len(centers))
