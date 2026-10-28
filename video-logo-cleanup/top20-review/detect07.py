from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));rows=[];tiles=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 650<=n<=2600 or n>=3750:
  y0,y1=(400,1150) if n<=2600 else (600,1000);x0,x1=(40,680) if n<=2600 else (0,500)
  g=cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); med=cv2.medianBlur(g,25);m=((g.astype(float)-med>40)&(med<100)).astype('uint8')*255
  count,lab,stats,cents=cv2.connectedComponentsWithStats(m)
  for x,y,w,h,area in stats[1:]:
   if not (5<=area<=3000 and 3<=w<=85 and 2<=h<=70 and .3<w/h<5):continue
   xx=x+x0; yy=y+y0
   patch=cv2.cvtColor(f[max(0,yy-7):yy+h+7,max(0,xx-7):xx+w+7],cv2.COLOR_BGR2GRAY)
   border=np.r_[patch[:4].ravel(),patch[-4:].ravel(),patch[:,:4].ravel(),patch[:,-4:].ravel()]
   if np.mean(border>110)>.08:continue
   rows.append([n,int(xx),int(yy),int(w),int(h),int(area)])
 n+=1
(D/'07-candidates.json').write_text(json.dumps(rows));print(n,len(rows))
