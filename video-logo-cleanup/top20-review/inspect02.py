from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'02-input-frozen.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f[330:700,140:620],cv2.COLOR_BGR2RGB));im.thumbnail((240,185));items.append((n,im));n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1920,1230));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*240,k//8*205));dr.text((k%8*240,k//8*205+185),str(n),fill='white')
 s.save(D/f'02-waist-{st}.jpg',quality=96)
print(n)
