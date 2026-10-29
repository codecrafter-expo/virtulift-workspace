from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');a=cv2.VideoCapture(str(p/'43-candidate-v3.mp4'));b=cv2.VideoCapture(str(p/'43-candidate-v5.mp4'));changed=[];items=[];n=0
while True:
 ok,x=a.read();ok2,y=b.read()
 if not ok:break
 assert ok2
 if (x!=y).any():
  changed.append(n);items.append((n,Image.fromarray(cv2.cvtColor(y[420:620,260:540],cv2.COLOR_BGR2RGB))))
 n+=1
for st in range(0,len(items),40):
 sheet=Image.new('RGB',(2240,1100));d=ImageDraw.Draw(sheet)
 for k,(n,im) in enumerate(items[st:st+40]):
  xx=k%8*280;yy=k//8*220;sheet.paste(im,(xx,yy));d.text((xx,yy+200),str(n),fill='white')
 sheet.save(p/f'43-v5-changed-{st}.jpg',quality=97)
(p/'43-v5-changed.json').write_text(json.dumps({'changed':changed,'decoded':n,'reference':'43-candidate-v3.mp4','note':'Changed-frame sheets are native waist crops; equality comparison is full frame.'},indent=2));print(len(changed),changed[:5],changed[-5:])
