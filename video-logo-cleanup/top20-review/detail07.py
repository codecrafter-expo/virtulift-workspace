import json,cv2
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review')
p=D/'07-review-progress.json';r=json.loads(p.read_text());r['context_frames_reviewed']=[0,8139];r['next_step']='Full-context source review complete at reduced tile size. Map tag, held-glyph and rear-waist boundaries and gaps at native detail; then repair and export QA. No output yet.';r['findings'][-1]='Native 4516 soft bluish thigh patch also present in aligned original frame4544 (28-frame prior-cut offset); preserve source lighting/softness.';r['findings'].append('Full context through8139 reviewed. Rear exposure continues through5279 and7290-7540; extra shirt-covered poses5424-5740 and6110-6309 need detail confirmation.');p.write_text(json.dumps(r,indent=2))
c=cv2.VideoCapture(str(D/'07-input-frozen.mp4'))
for label,a,b,box in [('tag',850,935,(200,450,620,1050)),('held1',1455,1580,(100,350,500,1100)),('held2',2268,2495,(0,330,620,1100)),('rear1',4860,5290,(40,650,370,880)),('rear2',7280,7550,(100,620,400,850)),('covered1',5424,5740,(40,600,440,900)),('covered2',6110,6309,(40,600,440,900))]:
 items=[];c.set(0 if False else cv2.CAP_PROP_POS_FRAMES,a)
 for n in range(a,b+1):
  ok,f=c.read()
  if not ok:raise RuntimeError(n)
  x,y,x2,y2=box;im=Image.fromarray(cv2.cvtColor(f[y:y2,x:x2],cv2.COLOR_BGR2RGB));im.thumbnail((310,310));items.append((n,im))
 for st in range(0,len(items),24):
  s=Image.new('RGB',(1240,1980));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(items[st:st+24]):
   xx=k%4*310;yy=k//4*330;s.paste(im,(xx,yy));dr.text((xx,yy+310),str(n),fill='white')
  s.save(D/f'07-detail-{label}-{st}.jpg',quality=96)
 print(label,len(items),flush=True)
c.release()
