from pathlib import Path
import json,cv2,numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).parent
a=cv2.VideoCapture(str(D/'09-input-frozen.mp4'));b=cv2.VideoCapture(str(D/'09-original-frozen.mp4'))
results=[]
for n in [0,30,164,269,270,275,276,437,438,439,500,841]:
 a.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=a.read();assert ok
 scores=[]
 for delta in [-1,0,1]:
  m=n+(28 if n>=438 else 0)+delta
  if m<0 or m>=870:continue
  b.set(cv2.CAP_PROP_POS_FRAMES,m);ok,g=b.read();assert ok
  diff=np.abs(f.astype(float)-g.astype(float));diff[365:415,100:250]=0
  scores.append([m,float(diff.mean())])
 results.append({'clean':n,'candidates':scores})
(D/'09-cut-map-check.json').write_text(json.dumps(results,indent=2)+'\n',newline='\n')
for label,start,end,box in [('held',0,95,(120,480,420,800)),('rear1',150,285,(150,420,400,680)),('rear2',510,560,(110,420,360,680))]:
 tiles=[]
 for n in range(start,end+1):
  a.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=a.read();assert ok
  x,y,xx,yy=box;im=Image.fromarray(cv2.cvtColor(f[y:yy,x:xx],cv2.COLOR_BGR2RGB));tiles.append((n,im))
 w,h=im.size
 for st in range(0,len(tiles),20):
  out=Image.new('RGB',(w*5,(h+20)*4));d=ImageDraw.Draw(out)
  for k,(n,im) in enumerate(tiles[st:st+20]):
   x=k%5*w;y=k//5*(h+20);out.paste(im,(x,y));d.text((x,y+h),str(n),fill='white')
  out.save(D/f'09-detail-{label}-{start+st}.jpg',quality=97)
print(results)
