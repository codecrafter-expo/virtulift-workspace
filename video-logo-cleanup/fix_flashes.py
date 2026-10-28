import cv2,numpy as np,subprocess,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
for name in ['opening-6s','turn-32-37s']:
 fs=np.load(D/(name+'-roi.npy'));raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(D/(name+'-clean.mp4')),'-vf','crop=300:350:580:1050','-f','rawvideo','-pix_fmt','bgr24','-']);out=np.frombuffer(raw,np.uint8).reshape(-1,350,300,3).copy();audit=json.loads((D/(name+'-v2-audit.json')).read_text())
 indices=list(range(116,130))+[133,163] if name=='opening-6s' else list(range(41,68))
 for i in indices:
  f=fs[i];_,_,cx,cy,_=audit[i]
  if name=='turn-32-37s' and 48<=i<=60:
   cx=[107,105,101,99,99,99,99,100,101,102,104,106,109][i-48];cy=np.interp(i,[48,50,55,60],[202,201,202,204])
  if name=='opening-6s' and i==163:cx,cy=208,172
  yy,xx=np.indices(f.shape[:2]);b,g,r=cv2.split(f.astype(float));dx=(xx-cx)/30;dy=(yy-cy)/30
  ellipse=((xx-cx)/13)**2+((yy-cy)/18)**2
  mask=(ellipse<1).astype('uint8')*255
  # Determine the real shirt edge using side columns outside the logo.
  white=(g>110)&(g-(b+r)/2>-18);pts=[]
  for x1 in list(range(round(cx)-30,round(cx)-18))+list(range(round(cx)+19,round(cx)+31)):
   if 0<=x1<300:
    lo=round(cy)-45;hi=round(cy)+5;ys=np.flatnonzero(white[lo:hi,x1]);
    if len(ys):pts.append((x1,int(ys[-1])+lo))
  if i!=163 and len(pts)>12:
   pts=np.array(pts);line=np.polyfit(pts[:,0],pts[:,1],1);boundary=line[0]*xx+line[1];mask[yy<boundary-1]=0
  sel=(abs(dx)<1.15)&(abs(dy)<1.05)&(ellipse>1.35)&(r-g>3)&(b-g>2)&(r-b<24)&(g<125)
  basis=np.stack([np.ones_like(dx),dx,dy,dx*dx,dx*dy,dy*dy],axis=-1);A=basis[sel];vals=f[sel].astype(float);coef=np.linalg.lstsq(A,vals,rcond=None)[0]
  for _ in range(3):
   err=np.linalg.norm(A@coef-vals,axis=1);keep=err<np.percentile(err,85);coef=np.linalg.lstsq(A[keep],vals[keep],rcond=None)[0]
  patch=np.clip(basis@coef,0,255);alpha=cv2.GaussianBlur(mask,(3,3),.55)/255
  # Blend to ORIGINAL so no earlier pale repair survives outside the new mask.
  out[i]=(f*(1-alpha[:,:,None])+patch*alpha[:,:,None]).astype('uint8')
  if name=='opening-6s' and i==163:
   mask[:]=0;cv2.ellipse(mask,(209,174),(8,14),-20,0,360,255,-1);out[i]=cv2.inpaint(f,mask,4,cv2.INPAINT_TELEA)
 if name=='opening-6s':
  for i in range(55,59):
   f=fs[i];gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);th=cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8));mask=np.zeros(gray.shape,np.uint8)
   mask[168:202,190:210]=(th[168:202,190:210]>12).astype('uint8')*255;mask=cv2.dilate(mask,np.ones((3,3),np.uint8));alpha=cv2.GaussianBlur(mask,(3,3),.4)/255
   patch=np.roll(f,12,axis=1);out[i]=(f*(1-alpha[:,:,None])+patch*alpha[:,:,None]).astype('uint8')
 np.save(D/(name+'-v3-roi.npy'),out)
 for start in range(0,len(fs),60):
  sheet=Image.new('RGB',(1500,780));dr=ImageDraw.Draw(sheet)
  for k,f in enumerate(out[start:start+60]):
   im=Image.fromarray(cv2.cvtColor(f[90:290],cv2.COLOR_BGR2RGB)).resize((150,100));x=k%10*150;y=k//10*130;sheet.paste(im,(x,y));dr.text((x,y+102),str(start+k),fill='white')
  sheet.save(D/(name+f'-v3-all-{start}.jpg'))
 print(name,'done',flush=True)
