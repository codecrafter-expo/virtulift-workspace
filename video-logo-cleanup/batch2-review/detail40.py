import cv2
from PIL import Image,ImageDraw
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'40-input-frozen.mp4'))
for st in range(327,467,24):
 s=Image.new('RGB',(1440,1040));dr=ImageDraw.Draw(s)
 for k,n in enumerate(range(st,min(st+24,467))):
  c.set(1,n);ok,f=c.read();assert ok
  im=Image.fromarray(cv2.cvtColor(f[430:670,180:420],cv2.COLOR_BGR2RGB));x=k%6*240;y=k//6*260;s.paste(im,(x,y));dr.text((x,y+240),str(n),fill='white')
 s.save(D/f'40-waist-{st}.jpg',quality=98)
c.release()
