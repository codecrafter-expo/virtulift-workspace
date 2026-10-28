from pathlib import Path
import cv2,sys,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');num=int(sys.argv[1]);c=cv2.VideoCapture(str(D/f'{num:02}-input-frozen.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f[330:1110,30:690],cv2.COLOR_BGR2RGB));im.thumbnail((180,213));items.append((n,im));n+=1
for st in range(0,len(items),64):
 s=Image.new('RGB',(1440,233*((min(64,len(items)-st)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(idx,im) in enumerate(items[st:st+64]):s.paste(im,(k%8*180,k//8*233));dr.text((k%8*180,k//8*233+213),str(idx),fill='white')
 s.save(D/f'{num:02}-body-{st}.jpg',quality=96)
print(n)
