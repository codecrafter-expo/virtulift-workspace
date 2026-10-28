from pathlib import Path
import cv2,numpy as np,json,ast
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'23-input-frozen.mp4'));templates=[]
for n,x,y,w,h in [(600,264,660,18,18),(500,143,698,15,14),(365,225,679,32,13)]:
 c.set(1,n);ok,f=c.read();templates.append(cv2.cvtColor(f[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY))
tree=ast.parse((D/'build23.py').read_text());A=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.AugAssign));c.set(1,0);n=0;rows=[];tiles=[]
while True:
 ok,f=c.read()
 if not ok:break
 for aa in A:
  if aa[0][0]<=n<=aa[-1][0]:
   cx=int(np.interp(n,[r[0] for r in aa],[r[1] for r in aa]));cy=int(np.interp(n,[r[0] for r in aa],[r[2] for r in aa]));x0=cx-55;y0=cy-30;roi=cv2.cvtColor(f[y0:cy+30,x0:cx+55],cv2.COLOR_BGR2GRAY);best=None
   for k,t in enumerate(templates):
    res=cv2.matchTemplate(roi,t,cv2.TM_CCOEFF_NORMED);_,score,_,(xx,yy)=cv2.minMaxLoc(res);h,w=t.shape
    rank=score-.001*((xx+w/2-55)**2+(yy+h/2-30)**2)**.5
    if best is None or rank>best[0]:best=[rank,score,x0+xx,y0+yy,w,h,k]
   _,score,x,y,w,h,k=best;rows.append([n,float(score),x,y,w,h,k])
   if n%5==0:
    im=Image.fromarray(cv2.cvtColor(f[y-15:y+h+15,x-15:x+w+15],cv2.COLOR_BGR2RGB)).resize((150,100));tiles.append((n,score,im))
 n+=1
(D/'23-top-tracks.json').write_text(json.dumps(rows))
for start in range(0,len(tiles),60):
 s=Image.new('RGB',(900,1250));dr=ImageDraw.Draw(s)
 for k,(n,score,im) in enumerate(tiles[start:start+60]):
  x=k%6*150;y=k//6*125;s.paste(im,(x,y));dr.text((x,y+102),f'{n} {score:.2f}',fill='white')
 s.save(D/f'23-template-{start}.jpg')
print(len(rows),len(tiles),flush=True)
