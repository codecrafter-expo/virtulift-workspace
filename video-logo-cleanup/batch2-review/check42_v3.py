from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(p/'42-candidate-v3.mp4'));items=[];context=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));z=im.copy();z.thumbnail((180,320));context.append((n,z))
 if any(a<=n<=b for a,b in [(275,325),(490,560),(793,840),(1140,1190)]):items.append((n,im.crop((120,620,340,790))))
 n+=1
for data,prefix,cols,rows,w,h in [(items,'42-v3-detail',6,5,220,170),(context,'42-v3-context',8,5,180,320)]:
 for st in range(0,len(data),cols*rows):
  s=Image.new('RGB',(cols*w,rows*(h+20)));d=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(data[st:st+cols*rows]):
   x=k%cols*w;y=k//cols*(h+20);s.paste(im,(x,y));d.text((x,y+h),str(n),fill='white')
  s.save(p/f'{prefix}-{st}.jpg',quality=97)
print('Extracted candidate QA sheets; not automatically reviewed')
