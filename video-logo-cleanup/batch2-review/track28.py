from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'28-input-frozen.mp4'));items=[];rows=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n<=85 or 203<=n<=230 or 267<=n<=299:
  if n<=85:
   cx=np.interp(n,[0,10,18,30,35,40,45,50,55,60,62,65,70,73,75,85],[315,279,262,275,280,267,252,246,249,244,244,248,247,240,235,235]);cy=np.interp(n,[0,10,18,30,35,40,45,50,55,60,62,65,70,73,75,85],[48,105,180,245,266,292,294,300,319,333,318,323,326,326,326,326])
  elif n<240:cx=np.interp(n,[203,210,215,220,225,230],[402,394,370,346,322,320]);cy=np.interp(n,[203,210,215,220,225,230],[430,433,440,452,457,457])
  else:cx=np.interp(n,[267,270,275,280,285,290,293,299],[330,330,340,345,362,383,388,390]);cy=np.interp(n,[267,270,275,280,285,290,293,299],[454,454,451,456,445,430,422,420])
  cx=int(cx);cy=int(cy);g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);t=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8));mask=((t>22)&(g>55)).astype(np.uint8)*255;roi=np.zeros_like(mask);roi[max(0,cy-20):cy+21,cx-20:cx+21]=255
  if n<86:roi[187:234]=0
  mask &= roi;ct,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cands=[]
  for con in ct:
   x,y,w,h=cv2.boundingRect(con)
   if not(2<=w<=14 and 2<=h<=12):continue
   if np.median(g[max(0,y-5):y+h+5,x-5:x+w+5])>110:continue
   cands.append((np.hypot(x+w/2-cx,y+h/2-cy),[n,x,y,w,h]))
  if cands:
   r=min(cands)[1];rows.append(r);_,x,y,w,h=r;cv2.rectangle(f,(x-2,y-2),(x+w+2,y+h+2),(0,0,255),1)
  im=Image.fromarray(cv2.cvtColor(f[max(0,cy-35):cy+35,cx-45:cx+45],cv2.COLOR_BGR2RGB)).resize((150,116));items.append((n,im))
 n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1200,136*((min(48,len(items)-st)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*150,k//8*136));dr.text((k%8*150,k//8*136+117),str(n),fill='white')
 s.save(D/f'28-target2-{st}.jpg')
(D/'28-boxes.json').write_text(json.dumps(rows));print(len(rows))
