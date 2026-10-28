from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(Path(__import__('json').loads((D/'paths.json').read_text())['output'])/'26_7672929075606113549_quality_v2.mp4'));items=[];detail=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f[330:1000,90:660],cv2.COLOR_BGR2RGB));im.thumbnail((168,198));items.append((n,im))
 if 160<=n<=240:
  im=Image.fromarray(cv2.cvtColor(f[450:800,120:450],cv2.COLOR_BGR2RGB));im.thumbnail((198,210));detail.append((n,im))
 n+=1
for typ,its,w,h in [('context',items,168,220),('back',detail,198,230)]:
 for st in range(0,len(its),48):
  s=Image.new('RGB',(w*6,h*((min(48,len(its)-st)+5)//6)));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(its[st:st+48]):
   x=k%6*w;y=k//6*h;s.paste(im,(x,y));dr.text((x,y+h-20),str(n),fill='white')
  s.save(D/f'26-v2-{typ}-{st}.jpg',quality=95)
