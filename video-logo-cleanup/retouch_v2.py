import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
for name in ['opening-6s','turn-32-37s']:
 fs=np.load(D/(name+'-roi.npy'));rows=json.loads((D/(name+'-detections.json')).read_text());out=fs.copy();audit=[]
 centers=np.array([[i,x+ w/2-580,y+h/2-1050] for i,rs in enumerate(rows) for x,y,w,h in rs])
 for i,f in enumerate(fs):
  visible=(i<=133 or 138<=i<=145 or 163<=i<=179) if name=='opening-6s' else (36<=i<=73 or 88<=i<=109)
  if not visible:audit.append([i,0]);continue
  cx=np.interp(i,centers[:,0],centers[:,1]);cy=np.interp(i,centers[:,0],centers[:,2])
  if name=='opening-6s' and 144<=i<=145:cx,cy=171,169
  if name=='opening-6s' and i==133:cx,cy=147,164
  if name=='opening-6s' and i==163:cx,cy=191,167
  b,g,r=cv2.split(f.astype(float)); white=((g>85)&(g-(b+r)/2>-25)).astype('uint8')*255
  th=cv2.morphologyEx(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
  yy,xx=np.indices(white.shape); win=((xx-cx)**2/25**2+(yy-cy)**2/25**2)<1
  core=((th>32)&(white>0)&win).astype('uint8')
  n,l,st,ct=cv2.connectedComponentsWithStats(core);cand=[]
  for j in range(1,n):
   x,y,w,h,a=st[j];xc,yc=ct[j];ds=((xc-cx)**2+(yc-cy)**2)**.5
   if a>7 and w<38 and h<42:cand.append((ds,j))
  if cand:
   _,j=min(cand);cx,cy=ct[j];x,y,w,h,a=st[j]
  else:
   w,h=10,20
  # Whole tracked region, never only white pixels (avoids ghost outlines).
  mask=np.zeros_like(white);cv2.ellipse(mask,(round(cx),round(cy)),(max(8,round(w/2)+5),max(13,round(h/2)+5)),0,0,360,255,-1)
  # Detect whether the logo touches the hem. Estimate hem from both flanks.
  pts=[]
  for dx in list(range(-30,-19))+list(range(20,31)):
   x1=round(cx)+dx
   if 0<=x1<300:
    lo=max(0,round(cy)-45);hi=min(350,round(cy)+7);ys=np.flatnonzero(white[lo:hi,x1])
    if len(ys):pts.append((x1,int(ys[-1])+lo))
  attached=False
  if len(pts)>10:
   pts=np.array(pts);line=np.polyfit(pts[:,0],pts[:,1],1);edge=line[0]*cx+line[1]
   attached=(cy-edge<25 and cy-edge>-8)
  if attached:
   # Preserve the white shirt above its inferred edge; erase the complete mark below.
   boundary=line[0]*xx+line[1];mask[yy<boundary-1]=0
   # Fit local fabric shading around the mask, excluding shirt, skin and logo.
   dx=(xx-cx)/35;dy=(yy-cy)/35
   sel=(abs(dx)<1.3)&(abs(dy)<1.1)&(mask==0)&(r-g>2)&(b-g>2)&(r-b<24)&(g<135)
   basis=np.stack([np.ones_like(dx),dx,dy,dx*dx,dx*dy,dy*dy],axis=-1)
   A=basis[sel]; vals=f[sel].astype(float)
   coef=np.linalg.lstsq(A,vals,rcond=None)[0]
   for _ in range(3):
    err=np.linalg.norm(A@coef-vals,axis=1);keep=err<np.percentile(err,85);coef=np.linalg.lstsq(A[keep],vals[keep],rcond=None)[0]
   patch=np.clip(basis@coef,0,255).astype('uint8')
   alpha=cv2.GaussianBlur(mask,(3,3),.55).astype(float)/255;alpha[yy<boundary-1]=0
   out[i]=(f*(1-alpha[:,:,None])+patch*alpha[:,:,None]).astype('uint8')
  else:out[i]=cv2.inpaint(f,mask,4,cv2.INPAINT_TELEA)
  audit.append([i,int(mask.sum()/255),float(cx),float(cy),bool(attached)])
 np.save(D/(name+'-v2-roi.npy'),out);(D/(name+'-v2-audit.json')).write_text(json.dumps(audit))
 for start in range(0,len(fs),60):
  sheet=Image.new('RGB',(1500,130*6));dr=ImageDraw.Draw(sheet)
  for k,f in enumerate(out[start:start+60]):
   im=Image.fromarray(cv2.cvtColor(f[90:290],cv2.COLOR_BGR2RGB)).resize((150,100));x=k%10*150;y=k//10*130;sheet.paste(im,(x,y));dr.text((x,y+102),str(start+k),fill='white')
  sheet.save(D/(name+f'-v2-all-{start}.jpg'))
 print(name,'done',flush=True)
