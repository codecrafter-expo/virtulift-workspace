from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'38-input-frozen.mp4'));s=Image.new('RGB',(1200,1300));d=ImageDraw.Draw(s)
for k,n in enumerate(range(112,136)):
 c.set(1,n);ok,f=c.read();assert ok
 x=k%4*300;y=k//4*215;s.paste(Image.fromarray(cv2.cvtColor(f[700:895,230:530],cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+195),str(n),fill='white')
s.save(D/'38-waist.jpg',quality=98)
