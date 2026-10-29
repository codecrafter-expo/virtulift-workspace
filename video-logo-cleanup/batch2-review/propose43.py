from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');mp=json.loads((p/'43-cut-map-full.json').read_text());want={r['original'] for r in mp if 50<=r['output']<=96};orig={};c=cv2.VideoCapture(str(p/'43-original-frozen.mp4'));n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in want:orig[n]=f
 n+=1
c.release();c=cv2.VideoCapture(str(p/'43-input-frozen.mp4'));n=0;rows=[];items=[]
while True:
 ok,f=c.read()
 if not ok:break
 if 50<=n<=96 or 487<=n<=674:
  if n<=96:f=orig[mp[n]['original']]
  roi=f[440:565,285:520]; z=roi.astype('int16');mask=((z.min(2)>145)&((z.max(2)-z.min(2))<40)).astype('uint8');cnt,lab,stats,cent=cv2.connectedComponentsWithStats(mask);boxes=[]
  for x,y,w,h,area in stats[1:]:
   if 3<=area<=150 and w<=22 and h<=22:boxes.append([int(x+285),int(y+440),int(w),int(h)])
  rows.append({'frame':n,'boxes':boxes});im=Image.fromarray(cv2.cvtColor(f[420:610,260:540],cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(im)
  for x,y,w,h in boxes:d.rectangle((x-260-3,y-420-3,x-260+w+3,y-420+h+3),outline='red')
  items.append((n,im))
 n+=1
for st in range(0,len(items),40):
 s=Image.new('RGB',(2240,1050));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+40]):
  x=k%8*280;y=k//8*210;s.paste(im,(x,y));d.text((x,y+190),str(n),fill='white')
 s.save(p/f'43-mask-proposals-{st}.jpg',quality=97)
(p/'43-mask-proposals.json').write_text(json.dumps(rows,indent=2));print('proposals',len(rows),'no detection',[r['frame'] for r in rows if not r['boxes']])

