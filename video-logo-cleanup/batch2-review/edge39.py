from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');a=cv2.VideoCapture(str(D/'39-input-frozen.mp4'));b=cv2.VideoCapture('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders/batch2_quality_v1/39_7593788472960372023_quality_v2.mp4');r=json.loads((D/'39-mask-proposal.json').read_text());s=Image.new('RGB',(960,640));dr=ImageDraw.Draw(s)
for k,n in enumerate(range(53,57)):
 x,y,w,h=r[n]['bbox'];x+=w//2;y+=h//2
 for j,c in enumerate([a,b]):
  c.set(1,n);ok,f=c.read();assert ok
  im=Image.fromarray(cv2.cvtColor(f[y-20:y+20,x-30:x+30],cv2.COLOR_BGR2RGB)).resize((240,160));s.paste(im,(k*240,j*320));dr.text((k*240,j*320+160),f'{n} '+('source' if j==0 else 'v2'),fill='white')
s.save(D/'39-edge-compare.jpg',quality=99)
