from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');rows={r[0]:r[1:5] for r in json.loads((D/'05-candidates.json').read_text())};c=cv2.VideoCapture(str(D/'05-input-frozen.mp4'));s=Image.new('RGB',(1026,400));dr=ImageDraw.Draw(s)
for i,n in enumerate([107,112,406,415,450,510]):
 c.set(cv2.CAP_PROP_POS_FRAMES,n);_,f=c.read();x,y,w,h=rows[n];g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);res=g.astype(float)-cv2.medianBlur(g,15).astype(float);mask=np.zeros(g.shape,np.uint8);mask[y:y+h,x+2:x+w-2]=(res[y:y+h,x+2:x+w-2]>8)*255;mask=cv2.dilate(mask,np.ones((3,3),np.uint8));fixed=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 for j,a in enumerate([f,fixed]):
  im=Image.fromarray(cv2.cvtColor(a[y-15:y+33,x-20:x+37],cv2.COLOR_BGR2RGB)).resize((171,144));s.paste(im,(i*171,j*180));dr.text((i*171,j*180+144),str(n),fill='white')
s.save(D/'05-glyph-test.jpg',quality=98)
