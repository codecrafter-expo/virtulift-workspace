from pathlib import Path
import json,cv2,numpy as np,sys
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);p=B/'24_7525637488191229215_quality_v4.mp4';cap=cv2.VideoCapture(str(p));n=0;detail=[];context=[]
while True:
 ok,f=cap.read()
 if not ok:break
 if n<767 or n>999:
  n+=1;continue
 if 760<=n<=800:
  # Full moving logo region, including silhouette and seam.
  im=Image.fromarray(cv2.cvtColor(f[410:490,175:255],cv2.COLOR_BGR2RGB)).resize((200,180));detail.append((n,im))
 else:
  im=Image.fromarray(cv2.cvtColor(f[200:750,60:500],cv2.COLOR_BGR2RGB));im.thumbnail((176,220));context.append((n,im))
 if n in [0,72,73]:cv2.imwrite(str(D/f'24-v4-boundary-{n}.jpg'),f)
 n+=1
for typ,items,tw,th,cols in [('detail',detail,200,205,6),('context',context,176,245,6)]:
 for start in range(0,len(items),48):
  s=Image.new('RGB',(tw*cols,th*((min(48,len(items)-start)+cols-1)//cols)));dr=ImageDraw.Draw(s)
  for k,(nn,im) in enumerate(items[start:start+48]):
   x=k%cols*tw;y=k//cols*th;s.paste(im,(x,y));dr.text((x,y+th-20),f'V4 f{nn} {nn/30:.3f}s',fill='white')
  s.save(D/f'24-v4-{typ}-{start}.jpg',quality=95)
print(n,len(detail),len(context),flush=True)

