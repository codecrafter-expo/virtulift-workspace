from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path(__file__).parent
keys=np.array([[0,237,590,26,44],[9,342,484,20,8],[10,355,476,19,6],[11,365,472,19,5],[12,377,467,19,5],[13,388,465,19,5],[14,399,465,19,4],[15,402,464,19,4],[16,403,461,19,4],[17,405,459,19,4],[18,409,457,19,4],[19,416,452,19,4],[20,429,449,17,4],[21,433,455,17,5],[22,425,468,19,6],[23,410,479,21,9],[24,395,495,23,12],[25,375,517,23,19]])
c=cv2.VideoCapture(str(D/'09-original-frozen.mp4'));fs=[]
for n in range(201):
 ok,f=c.read();assert ok;fs.append(f)
# Caption is fixed on the screen. Protect its actual pixels, not its bounding box.
patches=[cv2.cvtColor(fs[k],cv2.COLOR_BGR2GRAY) for k in [30,90,150,200]]
hats=[cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((7,7),np.uint8)) for g in patches]
g=np.min(np.stack(hats),axis=0);protect=np.zeros(g.shape,np.uint8);protect[454:483,170:408]=(g[454:483,170:408]>18).astype(np.uint8)*255;protect=cv2.dilate(protect,np.ones((3,3),np.uint8))
cv2.imwrite(str(D/'09-held-v9-protect.png'),protect)

tiles=[];rec=[]
for n,cx,cy,rx,ry in keys:
 f=fs[n];m=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1)
 if n==0: cv2.ellipse(m,(cx,cy+8),(36,62),0,0,360,255,-1)
 if 9<=n<=23: cv2.ellipse(m,(cx,cy),(32,17),0,0,360,255,-1)
 if n>=24: cv2.ellipse(m,(cx,cy),(32,30),0,0,360,255,-1)
 m[protect>0]=0
 out=f.copy()
 for row in range(f.shape[0]):
  inds=np.flatnonzero(m[row])
  if len(inds)==0:continue
  left=max(0,int(inds[0])-5);right=min(f.shape[1]-1,int(inds[-1])+5)
  lp=np.arange(max(0,left-30),left+1);rp=np.arange(right,min(f.shape[1],right+31))
  lp=lp[(protect[row,lp]==0)&(f[row,lp].mean(axis=1)<205)];rp=rp[(protect[row,rp]==0)&(f[row,rp].mean(axis=1)<205)]
  if len(lp)==0 or len(rp)==0:continue
  l=np.median(f[row,lp[-8:]],axis=0);r=np.median(f[row,rp[:8]],axis=0)
  for col in inds:
   t=(col-left)/(right-left);out[row,col]=np.uint8(l*(1-t)+r*t)
 cv2.imwrite(str(D/f'09-held-v9-trial-{n}.png'),out);cv2.imwrite(str(D/f'09-held-v9-mask-{n}.png'),m)
 x=cx-50;y=cy-55;t=Image.fromarray(cv2.cvtColor(np.hstack([f[y:y+110,x:x+100],out[y:y+110,x:x+100]]),cv2.COLOR_BGR2RGB)).resize((400,220));tiles.append((n,t));rec.append({'frame':int(n),'ellipse':[int(cx),int(cy),int(rx),int(ry)],'protected_caption':True,'status':'trial'})
for st in range(0,len(tiles),9):
 im=Image.new('RGB',(1200,720));d=ImageDraw.Draw(im)
 for k,(n,t) in enumerate(tiles[st:st+9]):x=k%3*400;y=k//3*240;im.paste(t,(x,y));d.text((x,y+220),str(n),fill='white')
 im.save(D/f'09-held-v9-sheet-{st}.jpg',quality=97)
(D/'09-held-v9-trial-proposals.json').write_text(json.dumps(rec,indent=2)+'\n',newline='\n')
