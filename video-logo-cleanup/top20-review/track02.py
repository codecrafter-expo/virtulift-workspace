from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review')
keys=json.loads((D/'02-refined-keys.json').read_text())
windows=[(23,113),(130,151),(197,198),(244,402),(639,650)]
old={r[0]:r[1:] for r in json.loads((D/'02-boxes.json').read_text())}; templates=[]
tc=cv2.VideoCapture(str(D/'02-input-frozen.mp4'))
for tn in [94,104,244,300,350,650]:
 tc.set(cv2.CAP_PROP_POS_FRAMES,tn);ok,tf=tc.read();xx,yy,ww,hh=old[tn];templates.append(cv2.cvtColor(tf[yy-3:yy+hh+3,xx-3:xx+ww+3],cv2.COLOR_BGR2GRAY))
c=cv2.VideoCapture(str(D/'02-input-frozen.mp4'));rows=[];ims=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if any(a<=n<=b for a,b in windows):
  x=int(np.interp(n,[a[0] for a in keys],[a[1] for a in keys]));y=int(np.interp(n,[a[0] for a in keys],[a[2] for a in keys]));r=15
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);best=None
  for tpl in templates:
   res=cv2.matchTemplate(g[y-r:y+r,x-r:x+r],tpl,cv2.TM_CCOEFF_NORMED);_,val,_,loc=cv2.minMaxLoc(res)
   if best is None or val>best[0]:best=(val,loc,tpl.shape)
  val,(xx,yy),(hh,ww)=best;xx+=x-r;yy+=y-r;xx+=3;yy+=3;w=ww-6;h=hh-6
  if n>=25:
   rows.append([n,xx,yy,w,h]);cv2.rectangle(f,(xx-2,yy-2),(xx+w+2,yy+h+2),(0,255,0),1)
  im=Image.fromarray(cv2.cvtColor(f[y-45:y+45,x-55:x+55],cv2.COLOR_BGR2RGB)).resize((165,135));ims.append((n,im))
 n+=1
(D/'02-boxes.json').write_text(json.dumps(rows))
for st in range(0,len(ims),72):
 s=Image.new('RGB',(165*9,155*8));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(ims[st:st+72]):s.paste(im,(k%9*165,k//9*155));dr.text((k%9*165,k//9*155+135),str(n),fill='white')
 s.save(D/f'02-track-{st}.jpg',quality=96)
print(len(rows),len(ims))

