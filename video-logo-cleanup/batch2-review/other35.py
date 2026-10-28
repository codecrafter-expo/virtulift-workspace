from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'35-input-frozen.mp4'));ns=list(range(30,100))+list(range(419,550));frames={};i=0
while True:
 ok,f=c.read()
 if not ok:break
 if i in ns:frames[i]=f
 i+=1
for st in range(0,len(ns),30):
 s=Image.new('RGB',(1500,1500));d=ImageDraw.Draw(s)
 for k,n in enumerate(ns[st:st+30]):
  x=k%5*300;y=k//5*250;s.paste(Image.fromarray(cv2.cvtColor(frames[n][430:650,160:460],cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+220),str(n),fill='white')
 s.save(D/f'35-other-waist-{st}.jpg',quality=97)
