import cv2,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');props=json.loads((D/'34-mask-proposals.json').read_text());masks={}
for n in list(range(118,148))+list(range(405,443))+list(range(455,464)):
 boxes=props[str(n)]
 if n in [145,146,147]:boxes=[[167,544,3,6,0]]
 if n==405:boxes=[[197,575,3,5,0]]
 assert len(boxes)==1,(n,boxes)
 x,y,w,h,_=boxes[0];masks[n]=[x-2,y-2,x+w+2,y+h+2]
(D/'34-garment-masks-v1.json').write_text(json.dumps(masks,indent=2))
src=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7575659858871979295.mp4')
c=cv2.VideoCapture(str(src));items=[]
for n,box in masks.items():
 c.set(1,n+10);ok,f=c.read();assert ok
 x,y,x2,y2=box;m=np.zeros(f.shape[:2],np.uint8);m[y:y2,x:x2]=255
 q=cv2.inpaint(f,m,3,cv2.INPAINT_NS)
 im=Image.fromarray(cv2.cvtColor(q[515:590,150:240],cv2.COLOR_BGR2RGB)).resize((180,150));items.append((n,im))
c.release()
for st in range(0,len(items),35):
 s=Image.new('RGB',(1260,850));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+35]):
  x=k%7*180;y=k//7*170;s.paste(im,(x,y));d.text((x,y+150),str(n),fill='white')
 s.save(D/f'34-garment-trial-{st}.jpg',quality=97)
