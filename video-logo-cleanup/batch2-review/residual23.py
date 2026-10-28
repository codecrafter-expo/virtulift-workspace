import ast,cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['base']);t=ast.parse((D/'build23.py').read_text());A=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.AugAssign));a=json.loads((D/'23-top-candidates.json').read_text());by={}
for r in a:by.setdefault(r[0],[]).append(r)
c=cv2.VideoCapture(str(B/'renders/batch2_quality_v1/23_7636036148225264910_quality_v8.mp4'));n=0;rows=[];tiles=[]
while True:
 ok,f=c.read()
 if not ok:break
 for aa in A:
  if aa[0][0]<=n<=aa[-1][0]:
   cx=np.interp(n,[r[0] for r in aa],[r[1] for r in aa]);cy=np.interp(n,[r[0] for r in aa],[r[2] for r in aa])
   for row in by.get(n,[]):
    _,x,y,w,h,area=row
    if abs(x+w/2-cx)>35 or abs(y+h/2-cy)>18:continue
    patch=cv2.cvtColor(f[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY)
    if (patch>95).sum()<3:continue
    rows.append(row);im=Image.fromarray(cv2.cvtColor(f[y-15:y+h+15,x-20:x+w+20],cv2.COLOR_BGR2RGB)).resize((160,110));tiles.append((row,im))
 n+=1
(D/'23-v8-residuals.json').write_text(json.dumps(rows))
for start in range(0,len(tiles),60):
 s=Image.new('RGB',(960,1350));dr=ImageDraw.Draw(s)
 for k,(r,im) in enumerate(tiles[start:start+60]):
  x=k%6*160;y=k//6*135;s.paste(im,(x,y));dr.text((x,y+112),str(r[:3]),fill='white')
 s.save(D/f'23-v8-residuals-{start}.jpg')
print(len(rows),flush=True)
