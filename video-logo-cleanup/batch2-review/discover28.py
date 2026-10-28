from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'28-input-frozen.mp4'));rows=[];items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n<60 or 205<=n<=295:
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);t=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8));mask=((t>22)&(g>55)).astype(np.uint8)*255;roi=np.zeros_like(mask);roi[0:180 if n<60 else 500,150:450]=255
  if n>=60:roi[:350]=0
  mask &= roi
  ct,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
  for con in ct:
   x,y,w,h=cv2.boundingRect(con)
   if not(2<=w<=14 and 2<=h<=12):continue
   patch=g[max(0,y-5):y+h+5,x-5:x+w+5]
   if np.median(patch)>65:continue
   rows.append([n,x,y,w,h]);cv2.rectangle(f,(x-3,y-3),(x+w+3,y+h+3),(0,0,255),1)
  im=Image.fromarray(cv2.cvtColor(f[0:180,150:450] if n<60 else f[340:510,150:450],cv2.COLOR_BGR2RGB)).resize((240,144));items.append((n,im))
 n+=1
for st in range(0,len(items),40):
 s=Image.new('RGB',(1200,164*((min(40,len(items)-st)+4)//5)));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+40]):s.paste(im,(k%5*240,k//5*164));dr.text((k%5*240,k//5*164+145),str(n),fill='white')
 s.save(D/f'28-detect-{st}.jpg')
(D/'28-detected.json').write_text(json.dumps(rows));print(len(rows))
