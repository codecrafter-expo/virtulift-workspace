import cv2,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
keys={ 'opening-6s':[[0,730,1206],[10,696,1214],[20,696,1228],[30,724,1230],[40,768,1230],[50,785,1230],[60,785,1230],[70,785,1230],[80,788,1240],[90,796,1230],[100,780,1228],[110,746,1218],[120,740,1210],[130,736,1210],[140,732,1210],[150,705,1170],[160,785,1218],[170,818,1218],[179,830,1218]], 'turn-32-37s':[[0,800,1240],[30,800,1240],[40,732,1250],[50,680,1250],[60,690,1258],[70,724,1268],[80,730,1260],[90,760,1260],[100,760,1268],[110,740,1260],[149,740,1260]]}
for name,ks in keys.items():
 c=cv2.VideoCapture(str(D/(name+'.mp4')));rows=[];thumbs=[];i=0; ks=np.array(ks)
 while True:
  ok,f=c.read()
  if not ok:break
  cx=np.interp(i,ks[:,0],ks[:,1]);cy=np.interp(i,ks[:,0],ks[:,2]);roi=f[1050:1400,580:880];b,g,r=cv2.split(roi.astype(float));m=((g-(r+b)/2>-24)&(g>90)).astype('uint8')*255
  n,l,st,ct=cv2.connectedComponentsWithStats(m);cand=[]
  for j in range(1,n):
   x,y,w,h,a=st[j];xx,yy=ct[j]+[580,1050];dist=((xx-cx)**2+(yy-cy)**2)**.5
   if 8<a<650 and 2<=w<30 and 5<h<38 and dist<38:cand.append((dist,j))
  hits=[]
  if cand:
   _,j=min(cand);x,y,w,h,a=st[j];hits=[[int(x+580),int(y+1050),int(w),int(h)]]
  rows.append(hits)
  if i%5==0:
   for x,y,w,h in hits:cv2.rectangle(f,(x-3,y-3),(x+w+3,y+h+3),(0,255,0),2)
   im=Image.fromarray(cv2.cvtColor(f[1050:1350,580:880],cv2.COLOR_BGR2RGB));im=im.resize((150,150));thumbs.append((i,im))
  i+=1
 (D/(name+'-detections.json')).write_text(json.dumps(rows));out=Image.new('RGB',(900,170*((len(thumbs)+5)//6)));dr=ImageDraw.Draw(out)
 for k,(i,im) in enumerate(thumbs):x=k%6*150;y=k//6*170;out.paste(im,(x,y));dr.text((x,y+150),str(i),fill='white')
 out.save(D/(name+'-detections.jpg')); print(name,len(rows),sum(bool(x) for x in rows),flush=True)
