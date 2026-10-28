from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');out=Path('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders/batch2_quality_v1/39_7593788472960372023_quality_v3.mp4');c=cv2.VideoCapture(str(out));r=json.loads((D/'39-mask-proposal.json').read_text());tiles=[]
for n in range(72):
 ok,f=c.read();assert ok
 x,y,w,h=r[min(n,56)]['bbox'];x+=w//2;y+=h//2
 im=Image.fromarray(cv2.cvtColor(f[y-40:y+40,x-50:x+50],cv2.COLOR_BGR2RGB)).resize((200,160));tiles.append(im)
for st in range(0,72,30):
 s=Image.new('RGB',(1200,900));dr=ImageDraw.Draw(s)
 for k,im in enumerate(tiles[st:st+30]):
  x=k%6*200;y=k//6*180;s.paste(im,(x,y));dr.text((x,y+160),str(st+k),fill='white')
 s.save(D/f'39-v3-detail-{st}.jpg',quality=98)
