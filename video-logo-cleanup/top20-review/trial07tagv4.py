import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));c.set(cv2.CAP_PROP_POS_FRAMES,864);frames={}
for n in range(864,937):
 ok,f=c.read();frames[n]=f
c.release();gray={n:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for n,f in frames.items()}
polys={int(n):np.float32(p) for n,p in json.loads((D/'07-tag-polygons-proposed.json').read_text()).items() if int(n)<=917}
seed=np.float32([[403,869],[470,886],[466,907],[400,890]])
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
items=[];out={}
for n,p in sorted(polys.items()):
 if n<=885:
  u=(p[1]-p[0]);u=u/np.linalg.norm(u);v=p[3]-p[0];v=v/np.linalg.norm(v)
  p[0]-=u*30+v*30;p[3]-=u*30;p[1]-=v*30
 f=frames[n];g=gray[n];region=np.zeros(g.shape,np.uint8);cv2.fillConvexPoly(region,p.astype(np.int32),255)
 # Dark lettering on light tag only, keep edge silhouette intact.
 bg=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8));mask=((bg.astype(float)-g>3)&(bg>145)&(region>0)).astype(np.uint8)*255
 mask=cv2.dilate(mask,np.ones((3,3),np.uint8));mask[region==0]=0
 # Fit local tag illumination from unprinted light pixels, then replace only lettering.
 yy,xx=np.indices(g.shape);ring=cv2.dilate(region,np.ones((13,13),np.uint8))>0
 usable=ring&(g>155)&(bg.astype(float)-g<4)
 coords=np.column_stack([np.ones(usable.sum()),xx[usable]-p[:,0].mean(),yy[usable]-p[:,1].mean()])
 coef=np.linalg.lstsq(coords,f[usable].astype(float),rcond=None)[0]
 ys,xs=np.where(mask>0);edited=f.copy()
 # Soft two-pixel transition on the glyph mask; retain source edges outside the tag.
 alpha=cv2.GaussianBlur(mask.astype(np.float32)/255,(5,5),.8);alpha[bg<145]=0
 ys,xs=np.where(alpha>0)
 pred=np.column_stack([np.ones(len(xs)),xs-p[:,0].mean(),ys-p[:,1].mean()])@coef
 aa=alpha[ys,xs,None];edited[ys,xs]=np.clip(f[ys,xs]*(1-aa)+pred*aa,0,255).astype(np.uint8)
 out[n]=p.tolist();cx,cy=p.mean(0).astype(int);x=max(0,min(500,cx-110));y=max(0,min(1120,cy-80))
 pair=np.hstack([f[y:y+160,x:x+220],edited[y:y+160,x:x+220]])
 items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB))))
 cv2.imwrite(str(D/f'07-tag-v4-{n}.png'),edited)
for st in range(0,len(items),18):
 s=Image.new('RGB',(1320,1080));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+18]):s.paste(im,(k%3*440,k//3*180));dr.text((k%3*440,k//3*180+160),str(n)+' source / trial',fill='white')
 s.save(D/f'07-tag-v4-sheet-{st}.jpg',quality=96)
(D/'07-tag-v4-polygons.json').write_text(json.dumps(out,indent=2));print(len(out))
