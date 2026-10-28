from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'26-input-frozen.mp4'));s=Image.new('RGB',(960,840));dr=ImageDraw.Draw(s);rows=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 172<=n<=200:
  cx=int(np.interp(n,[172,176,180,184,188,192,196,200],[137,178,215,236,251,255,257,263]));cy=int(np.interp(n,[172,176,180,184,188,192,196,200],[711,690,655,641,636,630,630,632]));g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);t=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((9,9),np.uint8));roi=t[cy-9:cy+10,cx-10:cx+11];ys,xs=np.where(roi>18)
  if len(xs):
   x=int(xs.min()+cx-10);y=int(ys.min()+cy-9);w=int(xs.max()-xs.min()+1);h=int(ys.max()-ys.min()+1);rows.append([n,x,y,w,h]);cv2.rectangle(f,(x-2,y-2),(x+w+2,y+h+2),(0,0,255),1)
  im=Image.fromarray(cv2.cvtColor(f[cy-25:cy+25,cx-30:cx+30],cv2.COLOR_BGR2RGB)).resize((160,140));k=n-172;s.paste(im,(k%6*160,k//6*168));dr.text((k%6*160,k//6*168+145),str(n),fill='white')
 n+=1
(D/'26-boxes.json').write_text(json.dumps(rows));s.save(D/'26-boxes.jpg');print(rows)
