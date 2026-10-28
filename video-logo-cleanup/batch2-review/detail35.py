import cv2
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'35-input-frozen.mp4'));s=Image.new('RGB',(1200,1200));d=ImageDraw.Draw(s)
for k,n in enumerate([30,60,90,120,128,135,210,240,450,480,520,550]):
 c.set(1,n);ok,f=c.read();assert ok
 im=Image.fromarray(cv2.cvtColor(f[360:640,160:460],cv2.COLOR_BGR2RGB));x=k%4*300;y=k//4*400;s.paste(im,(x,y));d.text((x,y+280),str(n),fill='white')
s.save(D/'35-native-triage.jpg',quality=97)
