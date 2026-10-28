import cv2,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review')
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'))
nums=[882,883,884,885,886,920,921,922,923,924,925,926,927,928,929,930,931,932,933,934,935,936]
p=json.loads((D/'07-tag-v10-polygons.json').read_text());items=[]
for n in nums:
 c.set(1,n);ok,f=c.read();e=cv2.imread(str(D/f'07-tag-v10-{n}.png'));q=p[str(n)];x=int(min(a[0] for a in q))-15;y=int(min(a[1] for a in q))-15;w=int(max(a[0] for a in q))-x+15;h=int(max(a[1] for a in q))-y+15
 import numpy as np
 pair=np.hstack([f[y:y+h,x:x+w],e[y:y+h,x:x+w]])
 im=Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB));im.thumbnail((600,230));items.append((n,im))
for st in range(0,len(items),8):
 s=Image.new('RGB',(1200,1040));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+8]):
  im=im.resize((im.width*2,im.height*2));im.thumbnail((600,230));s.paste(im,(k%2*600,k//2*260));d.text((k%2*600,k//2*260+235),str(n)+' source / v10',fill='white')
 s.save(D/f'07-tag-v10-spots-{st}.png')
c.release()
