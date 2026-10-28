import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['base']);p=D/'23-input-frozen.mp4';c=cv2.VideoCapture(str(p));found=[];tiles=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);roi=g[620:850,50:620];top=cv2.morphologyEx(roi,cv2.MORPH_TOPHAT,np.ones((13,13),np.uint8));binary=((top>35)&(roi>85)).astype(np.uint8);num,lab,stats,cent=cv2.connectedComponentsWithStats(binary)
 for idx in range(1,num):
  x,y,w,h,a=stats[idx];x+=50;y+=620
  if a<2 or a>150 or w>35 or h>19:continue
  cx,cy=map(int,(cent[idx]+[50,620]));patch=g[max(0,y-5):y+h+5,max(0,x-6):x+w+6]
  if np.percentile(patch,65)>80:continue
  found.append([n,int(x),int(y),int(w),int(h),int(a)])
  if n%10==0:
   crop=f[cy-35:cy+35,cx-45:cx+45];tiles.append((n,x,y,Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)).resize((180,140))))
 n+=1
(D/'23-candidates.json').write_text(json.dumps(found),encoding='utf-8')
for start in range(0,len(tiles),60):
 s=Image.new('RGB',(1080,1700));dr=ImageDraw.Draw(s)
 for k,(n,x,y,im) in enumerate(tiles[start:start+60]):
  xx=k%6*180;yy=k//6*170;s.paste(im,(xx,yy));dr.text((xx,yy+142),f'f{n} ({x},{y})',fill='white')
 s.save(D/f'23-detect-{start}.jpg')
print('candidates',len(found),'tiles',len(tiles),flush=True)
