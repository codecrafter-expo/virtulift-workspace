from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');src=Path('C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/videos/7525637488191229215.mp4');c=cv2.VideoCapture(str(src));rows=[];tiles=[];i=0;n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 28<=i<=44:i+=1;continue
 i+=1;g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((15,15),np.uint8));binary=((th>32)&(g>100)).astype(np.uint8);binary[:280]=0;binary[650:]=0;binary[:,:100]=0;binary[:,430:]=0
 ct,lab,stats,cent=cv2.connectedComponentsWithStats(binary)
 for j in range(1,ct):
  x,y,w,h,a=map(int,stats[j]);cx=x+w//2;cy=y+h//2
  if not (2<=a<=120 and w<18 and h<22):continue
  patch=f[y-5:y+h+5,x-5:x+w+5].astype(float);ring=np.ones(patch.shape[:2],bool);ring[5:5+h,5:5+w]=False;pix=patch[ring];blue=(pix[:,0]>pix[:,2]*1.15)&(pix[:,2]<115)
  if blue.mean()<.72:continue
  rows.append([n,x,y,w,h,a]);im=Image.fromarray(cv2.cvtColor(f[cy-30:cy+30,cx-40:cx+40],cv2.COLOR_BGR2RGB)).resize((160,120));tiles.append((n,x,y,im))
 n+=1
(D/'24-candidates.json').write_text(json.dumps(rows))
for start in range(0,len(tiles),48):
 s=Image.new('RGB',(960,1160));dr=ImageDraw.Draw(s)
 for k,(nn,x,y,im) in enumerate(tiles[start:start+48]):
  xx=k%6*160;yy=k//6*145;s.paste(im,(xx,yy));dr.text((xx,yy+122),f'{nn}: {x},{y}',fill='white')
 s.save(D/f'24-candidates-{start}.jpg')
print(n,len(rows))
