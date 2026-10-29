from pathlib import Path
import cv2
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(p/'43-candidate-v3.mp4'));context=[];native=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));thumb=im.copy();thumb.thumbnail((180,320));context.append((n,thumb))
 if 45<=n<=100 or 480<=n<=680:native.append((n,im.crop((260,420,540,620))))
 n+=1
for name,items,w,h in [('context',context,180,320),('native',native,280,200)]:
 for st in range(0,len(items),40):
  s=Image.new('RGB',(8*w,5*(h+20)));d=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(items[st:st+40]):
   x=k%8*w;y=k//8*(h+20);s.paste(im,(x,y));d.text((x,y+h),str(n),fill='white')
  s.save(p/f'43-v3-{name}-{st}.jpg',quality=97)
print('Extracted',len(context),'context',len(native),'native; not reviewed automatically')

