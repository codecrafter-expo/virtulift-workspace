from pathlib import Path
import cv2,json,sys
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');num=int(sys.argv[1]);c=cv2.VideoCapture(str(D/f'{num:02}-input-frozen.mp4'));fps=c.get(cv2.CAP_PROP_FPS);items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n%round(fps)==0:
  im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((180,320));items.append((n,im))
 n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1440,340*((min(48,len(items)-st)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*180,k//8*340));dr.text((k%8*180,k//8*340+320),str(n),fill='white')
 s.save(D/f'{num:02}-overview-{st}.jpg',quality=95)
print(c.get(cv2.CAP_PROP_FRAME_COUNT),fps)
