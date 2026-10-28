import cv2
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review')
c=cv2.VideoCapture(str(D/'34-input-frozen.mp4'))
s=Image.new('RGB',(1500,1150));d=ImageDraw.Draw(s)
for k,n in enumerate(range(461,491)):
 c.set(1,n);ok,f=c.read();assert ok
 im=Image.fromarray(cv2.cvtColor(f[440:650,100:350],cv2.COLOR_BGR2RGB));x=k%6*250;y=k//6*230;s.paste(im,(x,y));d.text((x,y+210),str(n),fill='white')
s.save(D/'34-waist-tail.jpg',quality=97)
c.release()
