import json,math,cv2
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');r=json.loads((D/'07-bright-candidates.json').read_text())+json.loads((D/'07-candidates.json').read_text());by={}
for row in r:by.setdefault(row[0],[]).append(row)
selected={}
for seed,cx,cy in [(5040,198,748),(5100,217,775),(5220,254,747),(7320,274,687),(7380,312,697),(7440,284,705),(7500,286,713),(7530,165,751)]:
 for direction in [-1,1]:
  px,py=cx,cy;miss=0
  for n in range(seed,max(649,seed-500) if direction<0 else min(8140,seed+500),direction):
   opts=[a for a in by.get(n,[]) if math.hypot(a[1]+a[3]/2-px,a[2]+a[4]/2-py)<45 and (a[3]<35 if seed>=3750 else a[3]>8)]
   if not opts:
    miss+=1
    if miss>3:break
    continue
   a=min(opts,key=lambda a:math.hypot(a[1]+a[3]/2-px,a[2]+a[4]/2-py));px,py=a[1]+a[3]/2,a[2]+a[4]/2;selected[n]=a;miss=0
rows=sorted(selected.values());(D/'07-rear-proposals.json').write_text(json.dumps(rows));print(len(rows),min(selected),max(selected))
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in selected:
  _,x,y,w,h,_=selected[n];cx=x+w//2;cy=y+h//2;im=Image.fromarray(cv2.cvtColor(f[max(0,cy-60):cy+60,max(0,cx-80):cx+80],cv2.COLOR_BGR2RGB)).resize((240,180));items.append((n,im))
 n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1440,1200));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%6*240,k//6*150)) if False else None
 s=Image.new('RGB',(1440,1600));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%6*240,k//6*200));dr.text((k%6*240,k//6*200+180),str(n),fill='white')
 s.save(D/f'07-rear-{st}.jpg',quality=95)
