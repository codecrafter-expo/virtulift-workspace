from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review'); c=cv2.VideoCapture(str(D/'39-input-frozen.mp4'))
for start,end in [(0,72),(250,305)]:
 for st in range(start,end,24):
  s=Image.new('RGB',(1200,840));dr=ImageDraw.Draw(s)
  for k,n in enumerate(range(st,min(st+24,end))):
   c.set(1,n);ok,f=c.read();assert ok
   im=Image.fromarray(cv2.cvtColor(f[630:820,200:500],cv2.COLOR_BGR2RGB));x=k%4*300;y=k//4*140
   im=im.crop((0,0,300,120));s.paste(im,(x,y));dr.text((x,y+120),str(n),fill='white')
  s.save(D/f'39-detail-{st}.jpg',quality=97)
c.release()
