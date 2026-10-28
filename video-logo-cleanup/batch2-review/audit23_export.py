import ast,cv2,numpy as np,json,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['base']);tree=ast.parse((D/'build23.py').read_text());A=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='A' for t in n.targets));A+=sum([ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='A'],[]);p=B/'renders/batch2_quality_v1/23_7636036148225264910_quality_v8.mp4';c=cv2.VideoCapture(str(p));tiles=[];context=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 matched=False
 for aa in A:
  if aa[0][0]<=n<=aa[-1][0]:
   cx=int(np.interp(n,[r[0] for r in aa],[r[1] for r in aa]));cy=int(np.interp(n,[r[0] for r in aa],[r[2] for r in aa]));im=Image.fromarray(cv2.cvtColor(f[cy-35:cy+35,cx-50:cx+50],cv2.COLOR_BGR2RGB)).resize((200,140));tiles.append((n,im));matched=True
 if not matched:
  im=Image.fromarray(cv2.cvtColor(f[600:900,80:620],cv2.COLOR_BGR2RGB));im.thumbnail((270,150));context.append((n,im))
 n+=1
for typ,items,tw,th,cols in [('export',tiles,200,165,6),('context',context,270,175,4)]:
 for start in range(0,len(items),48):
  s=Image.new('RGB',(tw*cols,th*((min(48,len(items)-start)+cols-1)//cols)));dr=ImageDraw.Draw(s)
  for k,(nn,im) in enumerate(items[start:start+48]):
   x=k%cols*tw;y=k//cols*th;s.paste(im,(x,y));dr.text((x,y+th-22),f'V8 EXPORT f{nn} {nn/30:.3f}s',fill='white')
  s.save(D/f'23-v8-{typ}-{start}.jpg')
print(n,len(tiles),len(context),flush=True)
