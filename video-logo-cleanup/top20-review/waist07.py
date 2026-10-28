import cv2
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n>=3750 and n%30==0:
  items.append((n,Image.fromarray(cv2.cvtColor(f[600:1000,:500],cv2.COLOR_BGR2RGB)).resize((250,200))))
 n+=1
for st in range(0,len(items),36):
 s=Image.new('RGB',(1500,1320));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+36]):s.paste(im,(k%6*250,k//6*220));dr.text((k%6*250,k//6*220+200),str(n),fill='white')
 s.save(D/f'07-waist-overview-{st}.jpg',quality=95)
