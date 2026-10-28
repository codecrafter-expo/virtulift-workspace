from pathlib import Path
import cv2,json,numpy as np
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');a=cv2.VideoCapture(str(p/'42-candidate-v3.mp4'));b=cv2.VideoCapture(str(p/'42-candidate-v4.mp4'));changed=[];items=[];n=0
while True:
 ok,f=a.read();ok2,g=b.read();assert ok==ok2
 if not ok:break
 if not np.array_equal(f,g):
  changed.append(n);im=Image.fromarray(cv2.cvtColor(g,cv2.COLOR_BGR2RGB));im.thumbnail((180,320));items.append((n,im))
 if 830<=n<=836:Image.fromarray(cv2.cvtColor(g[620:790,120:340],cv2.COLOR_BGR2RGB)).save(p/f'42-v4-edge-{n}.png')
 n+=1
for st in range(0,len(items),40):
 s=Image.new('RGB',(1440,1700));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+40]):
  x=k%8*180;y=k//8*340;s.paste(im,(x,y));d.text((x,y+320),str(n),fill='white')
 s.save(p/f'42-v4-changed-{st}.jpg',quality=97)
(p/'42-v4-changed-frames.json').write_text(json.dumps({'changed_frames':changed,'total':len(changed),'unchanged_frames':1363-len(changed)},indent=2));print('changed',len(changed))
