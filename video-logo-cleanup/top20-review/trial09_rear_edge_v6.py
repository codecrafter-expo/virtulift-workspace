from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).parent;out=Image.new('RGB',(1200,640));d=ImageDraw.Draw(out)
for k,n in enumerate([231,232,233,234]):
 f=cv2.imread(str(D/f'09-rear-v2-trial-{n}.png'));g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
 # Remove only residual high-frequency bright specks, leaving silhouette and shade intact.
 m=np.zeros(g.shape,np.uint8)
 if n==232:
  cv2.ellipse(m,(243,582),(3,2),0,0,360,255,-1);cv2.ellipse(m,(242,595),(3,2),0,0,360,255,-1)
 if n==233:cv2.ellipse(m,(245,582),(3,2),0,0,360,255,-1)

 r=cv2.inpaint(f,m,2,cv2.INPAINT_NS);cv2.imwrite(str(D/f'09-rear-edge-v6-{n}.png'),r);cv2.imwrite(str(D/f'09-rear-edge-v6-mask-{n}.png'),m)
 for row,frame in enumerate([f,r]):
  t=Image.fromarray(cv2.cvtColor(frame[565:635,190:265],cv2.COLOR_BGR2RGB)).resize((300,280));out.paste(t,(k*300,row*320));d.text((k*300,row*320+280),f'{n} '+('before' if row==0 else 'after'),fill='white')
out.save(D/'09-rear-edge-v6-sheet.jpg',quality=97)
