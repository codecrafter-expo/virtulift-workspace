from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'09-original-frozen.mp4'));frames=[]
for n in range(276):
 ok,f=c.read();assert ok;frames.append(f)
stack=np.stack([cv2.cvtColor(f[377:406,107:243],cv2.COLOR_BGR2GRAY) for f in frames[:270]])
m=(np.percentile(stack,10,axis=0)>180).astype(np.uint8)*255
m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=1)
cv2.imwrite(str(D/'09-caption-mask.png'),m)
tiles=[]
for n in [0,10,30,60,90,120,150,164,200,240,269,270,275]:
 f=frames[n];mask=np.zeros(f.shape[:2],np.uint8)
 if n<270:mask[377:406,107:243]=m
 out=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 cv2.imwrite(str(D/f'09-caption-trial-{n}.png'),out)
 im=Image.fromarray(cv2.cvtColor(np.hstack((f[350:430,90:260],out[350:430,90:260])),cv2.COLOR_BGR2RGB)).resize((680,160));tiles.append((n,im))
for st in range(0,len(tiles),6):
 im=Image.new('RGB',(1360,540));d=ImageDraw.Draw(im)
 for k,(n,t) in enumerate(tiles[st:st+6]):x=k%2*680;y=k//2*180;im.paste(t,(x,y));d.text((x,y+160),str(n),fill='white')
 im.save(D/f'09-caption-trial-sheet-{st}.jpg',quality=97)
print('caption trials generated')
