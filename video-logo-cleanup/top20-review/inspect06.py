from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'06-input-frozen.mp4'));print(c.get(3),c.get(4));groups={'context':[],'waist':[]};n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));groups['context'].append((n,im.resize((144,256))))
 if 1000<=n<=2040:groups['waist'].append((n,im.crop((180,500,540,850)).resize((216,210))))
 n+=1
for kind,items in groups.items():
 w,h=(144,256) if kind=='context' else (216,210)
 for st in range(0,len(items),48):
  s=Image.new('RGB',(w*8,(h+20)*6));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*w,k//8*(h+20)));dr.text((k%8*w,k//8*(h+20)+h),str(n),fill='white')
  s.save(D/f'06-{kind}-{st}.jpg',quality=95)
