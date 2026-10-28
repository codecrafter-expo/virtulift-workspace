from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'36-input-frozen.mp4'));ns=list(range(104,160))+list(range(190,256));items=[];i=0
while True:
 ok,f=c.read()
 if not ok:break
 if i in ns:items.append((i,f[480:720,220:520]))
 i+=1
for st in range(0,len(items),30):
 s=Image.new('RGB',(1500,1560));d=ImageDraw.Draw(s)
 for k,(n,f) in enumerate(items[st:st+30]):
  x=k%5*300;y=k//5*260;s.paste(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+240),str(n),fill='white')
 s.save(D/f'36-waist-{st}.jpg',quality=98)
