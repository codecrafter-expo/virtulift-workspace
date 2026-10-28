from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');mapping=json.loads((p/'42-cut-map-full.json').read_text());c=cv2.VideoCapture(str(p/'42-original-frozen.mp4'))
keys=[[(280,184,695),(285,184,695),(295,190,698),(310,190,698),(320,185,701)],[(490,204,737),(500,204,737),(515,197,738),(530,206,740),(540,185,738),(550,160,739),(558,145,740)],[(795,235,690),(800,235,690),(805,282,697),(810,302,698),(815,284,665),(820,260,696),(825,254,693),(830,236,678),(837,225,670)],[(1143,276,672),(1150,276,672),(1160,270,667),(1170,270,660),(1180,280,661),(1188,265,665)]]
frames=[]
while True:
 ok,f=c.read()
 if not ok:break
 frames.append(f)
items=[];records=[]
for seq in keys:
 for n in range(seq[0][0],seq[-1][0]+1):
  x=float(np.interp(n,[a[0] for a in seq],[a[1] for a in seq]));y=float(np.interp(n,[a[0] for a in seq],[a[2] for a in seq]));f=frames[mapping[n]['original']].copy()
  x0=int(x)-20;y0=int(y)-22;crop=f[y0:y0+44,x0:x0+40];g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY);mask=(g>125).astype('uint8');num,lab,stats,cent=cv2.connectedComponentsWithStats(mask);opts=[]
  for j in range(1,num):
   a,b,w,h,area=stats[j];cx,cy=cent[j]
   if area>=2 and w<22 and h<22:opts.append(((cx-20)**2+(cy-22)**2,j))
  box=None
  if opts:
   j=min(opts)[1];a,b,w,h,area=map(int,stats[j]);box=[x0+a,y0+b,w,h];cv2.rectangle(f,(box[0]-2,box[1]-2),(box[0]+w+2,box[1]+h+2),(0,0,255),1)
  records.append({'frame':n,'bbox':box});im=Image.fromarray(cv2.cvtColor(f[620:790,120:340],cv2.COLOR_BGR2RGB));items.append((n,im))
for st in range(0,len(items),30):
 s=Image.new('RGB',(1320,950));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+30]):
  x=k%6*220;y=k//6*190;s.paste(im,(x,y));d.text((x,y+170),str(n),fill='white')
 s.save(p/f'42-mask-sequential-{st}.jpg',quality=98)
(p/'42-mask-sequential.json').write_text(json.dumps(records,indent=2));print(len(records))
