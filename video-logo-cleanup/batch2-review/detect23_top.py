import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');found=json.loads((D/'23-candidates.json').read_text());by={}
for r in found:by.setdefault(r[0],[]).append(r)
c=cv2.VideoCapture(str(D/'23-input-frozen.mp4'));n=0;sel=[];tiles=[]
while True:
 ok,f=c.read()
 if not ok:break
 if (0<=n<=60) or (350<=n<=715) or (830<=n<=940):
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
  for row in by.get(n,[]):
   _,x,y,w,h,a=row
   if not (90<x<340 and 640<y<740 and w<22 and h<15):continue
   patch=g[y-5:y+h+5,x-7:x+w+7];ring=np.ones(patch.shape,bool);ring[5:5+h,7:7+w]=False
   if np.percentile(patch[ring],85)>80 or np.median(patch[ring])>50:continue
   sel.append(row)
   if n%10==0:
    im=Image.fromarray(cv2.cvtColor(f[y-20:y+h+20,x-25:x+w+25],cv2.COLOR_BGR2RGB));im=im.resize((180,120));tiles.append((row,im))
 n+=1
(D/'23-top-candidates.json').write_text(json.dumps(sel))
for start in range(0,len(tiles),48):
 s=Image.new('RGB',(1080,1200));dr=ImageDraw.Draw(s)
 for k,(r,im) in enumerate(tiles[start:start+48]):
  x=k%6*180;y=k//6*150;s.paste(im,(x,y));dr.text((x,y+123),str(r[:3]),fill='white')
 s.save(D/f'23-top-detect-{start}.jpg')
print(len(sel),len(tiles),flush=True)
