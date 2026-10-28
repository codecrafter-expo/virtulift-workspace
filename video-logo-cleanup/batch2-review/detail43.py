from pathlib import Path
import cv2
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review'); c=cv2.VideoCapture(str(p/'43-input-frozen.mp4')); items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if (n<125 or 475<=n<=690) and n%5==0:
  im=Image.fromarray(cv2.cvtColor(f[390:650,160:490],cv2.COLOR_BGR2RGB));items.append((n,im))
 n+=1
for st in range(0,len(items),20):
 s=Image.new('RGB',(1650,1120));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+20]):
  x=k%5*330;y=k//5*280;s.paste(im,(x,y));d.text((x,y+260),str(n),fill='white')
 s.save(p/f'43-waist-triage-{st}.jpg',quality=97)
