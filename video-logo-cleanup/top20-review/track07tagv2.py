import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));frames={};c.set(cv2.CAP_PROP_POS_FRAMES,864)
for n in range(864,946):
 ok,f=c.read();frames[n]=f
c.release();gray={n:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for n,f in frames.items()}
seed=np.float32([[440,443],[516,490],[501,544],[414,495]])
polys={900:seed}
for direction,end in [(-1,863),(1,946)]:
 poly=seed.copy()
 for n in range(900,end,direction):
  if n==900:continue
  prev=n-direction;mask=np.zeros(gray[prev].shape,np.uint8);cv2.fillConvexPoly(mask,poly.astype(np.int32),255);mask=cv2.dilate(mask,np.ones((15,15),np.uint8))
  pts=cv2.goodFeaturesToTrack(gray[prev],100,.01,3,mask=mask)
  if pts is None or len(pts)<3:break
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[prev],gray[n],pts,None,winSize=(31,31),maxLevel=3)
  good=st.flatten()==1
  M,inliers=cv2.estimateAffinePartial2D(pts[good],q[good],method=cv2.RANSAC,ransacReprojThreshold=2)
  if M is None:break
  poly=cv2.transform(poly[None],M)[0];polys[n]=poly.copy()
(D/'07-tag-polygons-refined.json').write_text(json.dumps({str(n):p.tolist() for n,p in polys.items()},indent=2))
items=[]
for n,p in sorted(polys.items()):
 f=frames[n].copy();cv2.polylines(f,[p.astype(np.int32)],True,(0,255,0),1);cx,cy=p.mean(0).astype(int);x=max(0,min(480,cx-120));y=max(0,min(1080,cy-100));im=Image.fromarray(cv2.cvtColor(f[y:y+200,x:x+240],cv2.COLOR_BGR2RGB));items.append((n,im))
for st in range(0,len(items),24):
 s=Image.new('RGB',(1440,880));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+24]):s.paste(im,(k%6*240,k//6*220));dr.text((k%6*240,k//6*220+200),str(n),fill='white')
 s.save(D/f'07-tag-refined-overlay-{st}.jpg',quality=96)
print(len(polys),min(polys),max(polys))
