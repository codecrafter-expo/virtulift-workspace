from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).parent;out=Image.new('RGB',(1200,320));d=ImageDraw.Draw(out)
for k,(n,x,y) in enumerate([(231,241,589),(232,242,590),(233,243,590),(234,245,591)]):
 f=cv2.imread(str(D/f'09-rear-v2-trial-{n}.png'));m=np.zeros(f.shape[:2],np.float32);cv2.ellipse(m,(x,y),(7,10),0,0,360,1,-1);m=cv2.GaussianBlur(m,(5,5),1)[:,:,None];donor=np.roll(f,-12,axis=1).astype(float);ring=(m[:,:,0]>0.01)&(m[:,:,0]<0.25);shift=np.median((f.astype(float)-donor)[ring],axis=0);donor=np.clip(donor+shift,0,255);r=np.uint8(f*(1-m)+donor*m);cv2.imwrite(str(D/f'09-rear-edge-v4-{n}.png'),r)
 t=Image.fromarray(cv2.cvtColor(r[565:635,190:265],cv2.COLOR_BGR2RGB)).resize((300,280));out.paste(t,(k*300,0));d.text((k*300,280),str(n),fill='white')
out.save(D/'09-rear-edge-v4-sheet.jpg',quality=97)
