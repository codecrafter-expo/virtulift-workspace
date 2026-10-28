from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path(__file__).parent
keys=np.array([[0,237,590,26,44],[9,342,484,20,8],[10,355,476,19,6],[11,365,472,19,5],[12,377,467,19,5],[13,388,465,19,5],[14,399,465,19,4],[15,402,464,19,4],[16,403,461,19,4],[17,405,459,19,4],[18,409,457,19,4],[19,416,452,19,4],[20,429,449,17,4],[21,433,455,17,5],[22,425,468,19,6],[23,410,479,21,9],[24,395,495,23,12],[25,375,517,23,19]])
c=cv2.VideoCapture(str(D/'09-original-frozen.mp4'));fs=[]
for n in range(31):
 ok,f=c.read();assert ok;fs.append(f)
# Caption is fixed on the screen. Protect its actual pixels, not its bounding box.
g=cv2.cvtColor(fs[30],cv2.COLOR_BGR2GRAY);protect=np.zeros(g.shape,np.uint8);protect[454:483,170:408]=(g[454:483,170:408]>170).astype(np.uint8)*255;protect=cv2.dilate(protect,np.ones((3,3),np.uint8))
tiles=[];rec=[]
for n,cx,cy,rx,ry in keys:
 f=fs[n];m=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1)
 if n==0: cv2.ellipse(m,(cx,cy+8),(36,62),0,0,360,255,-1)
 if 9<=n<=23: cv2.ellipse(m,(cx,cy),(32,17),0,0,360,255,-1)
 if n>=24: cv2.ellipse(m,(cx,cy),(32,30),0,0,360,255,-1)
 m[protect>0]=0
 # Fit local smooth fabric shading outside the removal and protected text.
 x0=max(0,cx-55);x1=min(f.shape[1],cx+56);y0=max(0,cy-75);y1=min(f.shape[0],cy+76)
 yy,xx=np.mgrid[y0:y1,x0:x1];xx=(xx-cx)/55;yy=(yy-cy)/75
 X=np.stack([np.ones_like(xx),xx,yy,xx*yy,xx*xx,yy*yy],axis=-1)
 roi=f[y0:y1,x0:x1].astype(float);mm=m[y0:y1,x0:x1]
 valid=(mm==0)&(protect[y0:y1,x0:x1]==0)
 # Reject unrelated text and extreme highlights in the fit.
 gray=cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
 valid &= gray<210
 coef=np.linalg.lstsq(X[valid],roi[valid],rcond=None)[0]
 fill=np.clip(X@coef,0,255)
 alpha=cv2.GaussianBlur(mm.astype(float)/255,(9,9),2);alpha[protect[y0:y1,x0:x1]>0]=0
 out=f.copy();out[y0:y1,x0:x1]=np.uint8(np.clip(roi*(1-alpha[:,:,None])+fill*alpha[:,:,None],0,255));cv2.imwrite(str(D/f'09-held-v5-trial-{n}.png'),out);cv2.imwrite(str(D/f'09-held-v5-mask-{n}.png'),m)
 x=cx-50;y=cy-55;t=Image.fromarray(cv2.cvtColor(np.hstack([f[y:y+110,x:x+100],out[y:y+110,x:x+100]]),cv2.COLOR_BGR2RGB)).resize((400,220));tiles.append((n,t));rec.append({'frame':int(n),'ellipse':[int(cx),int(cy),int(rx),int(ry)],'protected_caption':True,'status':'trial'})
for st in range(0,len(tiles),9):
 im=Image.new('RGB',(1200,720));d=ImageDraw.Draw(im)
 for k,(n,t) in enumerate(tiles[st:st+9]):x=k%3*400;y=k//3*240;im.paste(t,(x,y));d.text((x,y+220),str(n),fill='white')
 im.save(D/f'09-held-v5-sheet-{st}.jpg',quality=97)
(D/'09-held-v5-trial-proposals.json').write_text(json.dumps(rec,indent=2)+'\n',newline='\n')
