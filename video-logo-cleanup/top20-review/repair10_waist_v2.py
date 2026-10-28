from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent;c=cv2.VideoCapture(str(p/'10-input-frozen.mp4'))
points={350:(172,601),351:(178,566),352:(198,512),353:(201,503),354:(213,485),358:(218,503),359:(220,527)}
saved=dict(np.load(p/'10-waist-candidate-v1.npz'));s=Image.new('RGB',(240,7*120));d=ImageDraw.Draw(s)
for row,(n,(x,y)) in enumerate(points.items()):
 c.set(1,n);ok,f=c.read();assert ok;out=f.copy()
 mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(x,y),(4,7),-25,0,360,255,-1)
 # Small mask filled from interior fabric to avoid skin contamination at the silhouette.
 if n in [358,359]:
  mask[:]=0;cv2.ellipse(mask,(x-1,y+2),(7,10),-25,0,360,255,-1)
  mask[(f[:,:,2].astype(float)-f[:,:,0].astype(float))>27]=0
 a=cv2.GaussianBlur(mask.astype(np.float32)/255,(3,3),.6)[...,None]
 donor=np.roll(f,-14,axis=1);out=np.clip(f*(1-a)+donor*a,0,255).astype(np.uint8);saved[str(n)]=out
 for col,im in enumerate([f,out]):
  s.paste(Image.fromarray(cv2.cvtColor(im[y-45:y+45,x-45:x+45],cv2.COLOR_BGR2RGB)),(col*120,row*120))
 d.text((0,row*120+92),str(n)+' source / repair',fill='white')
np.savez_compressed(p/'10-waist-candidate-v2.npz',**saved);s.save(p/'10-waist-comparison-v2.png')
(p/'10-waist-repair-v2.json').write_text(json.dumps({'additional_points':points,'method':'small feathered interior fabric donor14px right','candidate_frames':sorted(map(int,saved)),'status':'candidate; further source and export checks required'},indent=2))




