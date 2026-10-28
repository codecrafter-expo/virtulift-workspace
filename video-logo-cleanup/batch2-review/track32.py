from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'32-input-frozen.mp4'));items=[];rows=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 825<=n<=865:
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);top=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8));m=((g>100)&(top>30)).astype(np.uint8)*255;roi=np.zeros_like(m);roi[580:620,225:280]=255;m &=roi;co,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cand=[]
  for z in co:
   x,y,w,h=cv2.boundingRect(z)
   if 1<=w<=10 and 1<=h<=10:cand.append((-float(top[y:y+h,x:x+w].max()),[n,x,y,w,h]))
  if cand:
   r=min(cand)[1];rows.append(r);_,x,y,w,h=r;cv2.rectangle(f,(x-2,y-2),(x+w+2,y+h+2),(0,0,255),1)
  items.append((n,Image.fromarray(cv2.cvtColor(f[550:650,210:330],cv2.COLOR_BGR2RGB)).resize((180,150))))
 n+=1
s=Image.new('RGB',(1440,1020));dr=ImageDraw.Draw(s)
for k,(n,im) in enumerate(items):s.paste(im,(k%8*180,k//8*170));dr.text((k%8*180,k//8*170+151),str(n),fill='white')
s.save(D/'32-track.jpg',quality=95);(D/'32-boxes.json').write_text(json.dumps(rows));print(rows)
