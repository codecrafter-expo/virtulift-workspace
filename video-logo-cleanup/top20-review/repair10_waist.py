"""Video10 isolated waistband repair candidate; not a final export."""
from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
points={402:(298,480,9,13),403:(310,431,8,17),404:(309,405,8,15),405:(306,391,8,12),406:(307,398,8,13),407:(309,420,8,15)}
c=cv2.VideoCapture(str(p/'10-input-frozen.mp4')); saved={}; s=Image.new('RGB',(360,6*160));d=ImageDraw.Draw(s)
for row,(n,(x,y,rx,ry)) in enumerate(points.items()):
 c.set(1,n);ok,f=c.read();assert ok
 mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(x,y),(rx,ry),0,0,360,255,-1)
 out=cv2.inpaint(f,mask,3,cv2.INPAINT_NS);saved[str(n)]=out
 for col,im in enumerate([f,out]):
  crop=im[y-65:y+65,x-80:x+80];s.paste(Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)),(col*180,row*160))
 d.text((0,row*160+132),f'{n} source / candidate',fill='white')
c.release();np.savez_compressed(p/'10-waist-candidate-v1.npz',**saved);s.save(p/'10-waist-comparison-v1.png')
(p/'10-waist-repair-v1.json').write_text(json.dumps({'points':points,'method':'small elliptical NS inpaint radius3','status':'candidate pending export review','source_crop_review':[370,459]},indent=2))
