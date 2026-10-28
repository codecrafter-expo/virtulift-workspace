import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));c.set(cv2.CAP_PROP_POS_FRAMES,864);frames={}
for n in range(864,937):
 ok,f=c.read();frames[n]=f
c.release();gray={n:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for n,f in frames.items()}
polys={int(n):np.float32(p) for n,p in json.loads((D/'07-tag-polygons-refined.json').read_text()).items() if int(n)<=917}
seed=np.float32([[400,875],[474,887],[471,913],[397,900]])
polys[925]=seed
for direction,end in [(-1,919),(1,937)]:
 poly=seed.copy()
 for n in range(925,end,direction):
  if n==925:continue
  prev=n-direction;mask=np.zeros(gray[prev].shape,np.uint8);cv2.fillConvexPoly(mask,poly.astype(np.int32),255);mask=cv2.dilate(mask,np.ones((11,11),np.uint8));pts=cv2.goodFeaturesToTrack(gray[prev],100,.01,3,mask=mask)
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[prev],gray[n],pts,None,winSize=(21,21),maxLevel=3);good=st.flatten()==1
  M,_=cv2.estimateAffinePartial2D(pts[good],q[good],method=cv2.RANSAC,ransacReprojThreshold=2)
  if M is None:break
  poly=cv2.transform(poly[None],M)[0];polys[n]=poly.copy()
# Reset tracking for the earlier folded tag, where the later affine track drifts.
seed=np.float32([[360,450],[438,485],[435,520],[354,488]])
polys[880]=seed
for direction,end in [(-1,863),(1,887)]:
 poly=seed.copy()
 for n in range(880,end,direction):
  if n==880:continue
  prev=n-direction;mask=np.zeros(gray[prev].shape,np.uint8);cv2.fillConvexPoly(mask,poly.astype(np.int32),255)
  pts=cv2.goodFeaturesToTrack(gray[prev],100,.005,3,mask=cv2.dilate(mask,np.ones((9,9),np.uint8)))
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[prev],gray[n],pts,None,winSize=(25,25),maxLevel=3);good=st.flatten()==1
  M,_=cv2.estimateAffinePartial2D(pts[good],q[good],method=cv2.RANSAC,ransacReprojThreshold=2)
  if M is None:break
  poly=cv2.transform(poly[None],M)[0];polys[n]=poly.copy()
seed=np.float32([[429,465],[507,501],[500,535],[416,496]])
polys[885]=seed
for direction,end in [(-1,881),(1,887)]:
 poly=seed.copy()
 for n in range(885,end,direction):
  if n==885:continue
  prev=n-direction;mask=np.zeros(gray[prev].shape,np.uint8);cv2.fillConvexPoly(mask,poly.astype(np.int32),255)
  pts=cv2.goodFeaturesToTrack(gray[prev],100,.005,3,mask=cv2.dilate(mask,np.ones((9,9),np.uint8)))
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[prev],gray[n],pts,None,winSize=(25,25),maxLevel=3);good=st.flatten()==1
  M,_=cv2.estimateAffinePartial2D(pts[good],q[good],method=cv2.RANSAC,ransacReprojThreshold=2)
  if M is None:break
  poly=cv2.transform(poly[None],M)[0];polys[n]=poly.copy()
# Use the previously stable post-motion track; the new feature seed drifts onto a hand at929.
prior=json.loads((D/'07-tag-v8-polygons.json').read_text())
a=np.float32(prior['925']);b=np.float32([[400,875],[474,887],[471,913],[397,900]])
for n in range(920,937):
 H=cv2.getPerspectiveTransform(a,np.float32(prior[str(n)]))
 polys[n]=cv2.perspectiveTransform(b[None],H)[0]
items=[];out={}
for n,p in sorted(polys.items()):
 if False:
  u=(p[1]-p[0]);u=u/np.linalg.norm(u);v=p[3]-p[0];v=v/np.linalg.norm(v)
  p[0]-=u*15+v*8;p[3]-=u*15;p[1]-=v*8
 f=frames[n];g=gray[n];region=np.zeros(g.shape,np.uint8);cv2.fillConvexPoly(region,p.astype(np.int32),255)
 # Dark lettering on light tag only, keep edge silhouette intact.
 bg=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((17,17),np.uint8));mask=((bg.astype(float)-g>4)&(bg>125)&(region>0)).astype(np.uint8)*255
 mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
 if n>=920:mask=region.copy()
 edited=f.copy()
 if np.any(mask):
  x,y,w,h=cv2.boundingRect(mask);x=max(0,x-2);y=max(0,y-2);w=min(720-x,w+4);h=min(1280-y,h+4)
  patch=f[y:y+h,x:x+w].astype(np.float32);m=mask[y:y+h,x:x+w]>0
  for k in range(600):
   avg=cv2.filter2D(patch,-1,np.float32([[0,.25,0],[.25,0,.25],[0,.25,0]]));patch[m]=avg[m]
  edited[y:y+h,x:x+w]=np.clip(patch,0,255).astype(np.uint8)
 out[n]=p.tolist();cx,cy=p.mean(0).astype(int);x=max(0,min(500,cx-110));y=max(0,min(1120,cy-80))
 pair=np.hstack([f[y:y+160,x:x+220],edited[y:y+160,x:x+220]])
 items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB))))
 cv2.imwrite(str(D/f'07-tag-v10-{n}.png'),edited)
for st in range(0,len(items),18):
 s=Image.new('RGB',(1320,1080));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+18]):s.paste(im,(k%3*440,k//3*180));dr.text((k%3*440,k//3*180+160),str(n)+' source / trial',fill='white')
 s.save(D/f'07-tag-v10-sheet-{st}.jpg',quality=96)
(D/'07-tag-v10-polygons.json').write_text(json.dumps(out,indent=2));print(len(out))
