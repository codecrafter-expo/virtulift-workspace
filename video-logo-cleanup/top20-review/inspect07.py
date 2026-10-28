from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));n=0;items=[]
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));items.append((n,im.resize((180,320))))
 if len(items)==48:
  s=Image.new('RGB',(1440,2040));dr=ImageDraw.Draw(s)
  for k,(i,im) in enumerate(items):s.paste(im,(k%8*180,k//8*340));dr.text((k%8*180,k//8*340+320),str(i),fill='white')
  s.save(D/f'07-context-{items[0][0]}.jpg',quality=95);items=[]
 n+=1
if items:
 s=Image.new('RGB',(1440,340*((len(items)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(i,im) in enumerate(items):s.paste(im,(k%8*180,k//8*340));dr.text((k%8*180,k//8*340+320),str(i),fill='white')
 s.save(D/f'07-context-{items[0][0]}.jpg',quality=95)
print(n)
