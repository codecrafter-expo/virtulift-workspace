from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');a=cv2.VideoCapture(str(D/'09-garment-candidate-v2.mp4'));b=cv2.VideoCapture(str(D/'09-full-caption-candidate-v3.mp4'));same=[];changed=[];tiles=[];n=0
while True:
 ok,x=a.read();ok2,y=b.read()
 if not ok:assert not ok2;break
 assert ok2
 if np.array_equal(x,y):same.append(n)
 else:
  changed.append(n);tiles.append((n,Image.fromarray(cv2.cvtColor(y,cv2.COLOR_BGR2RGB)).resize((144,256))))
 n+=1
for st in range(0,len(tiles),60):
 out=Image.new('RGB',(144*10,276*6));d=ImageDraw.Draw(out)
 for k,(idx,im) in enumerate(tiles[st:st+60]):xx=k%10*144;yy=k//10*276;out.paste(im,(xx,yy));d.text((xx,yy+256),str(idx),fill='white')
 out.save(D/f'09-v3-changed-context-{st}.jpg',quality=96)
(D/'09-v3-pixel-comparison.json').write_text(json.dumps({'compared_frames':n,'identical_frames':same,'changed_frames':changed,'context_sheet_starts':list(range(0,len(tiles),60))},indent=2)+'\n')
print({'total':n,'identical':len(same),'changed':len(changed),'sheets':len(range(0,len(tiles),60))})
