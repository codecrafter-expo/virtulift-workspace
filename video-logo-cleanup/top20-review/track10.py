from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
v1=json.loads((p/'10-pink-filtered.json').read_text());v2={r['frame']:r['hits'] for r in json.loads((p/'10-pink-v2.json').read_text())}
wins=[(0,56),(156,167),(212,275),(327,373),(390,650),(745,830),(1090,1225)]
track={}
for lo,hi in wins:
 anchors=[(r['frame'],max(r['hits'],key=lambda h:h[4])) for r in v1 if lo<=r['frame']<=hi]
 ns=[n for n,h in anchors];xs=[h[0]+h[2]/2 for n,h in anchors];ys=[h[1]+h[3]/2 for n,h in anchors]
 for n in range(lo,hi+1):
  x=float(np.interp(n,ns,xs));y=float(np.interp(n,ns,ys))
  hits=[h for h in v2.get(n,[]) if np.hypot(h[0]+h[2]/2-x,h[1]+h[3]/2-y)<30]
  if hits:
   h=min(hits,key=lambda h:np.hypot(h[0]+h[2]/2-x,h[1]+h[3]/2-y)); x=h[0]+h[2]/2;y=h[1]+h[3]/2
  track[n]={'x':round(x),'y':round(y),'detected':bool(hits)}
c=cv2.VideoCapture(str(p/'10-input-frozen.mp4'));tiles=[];page=0
for n in range(1569):
 ok,f=c.read();assert ok
 if n not in track:continue
 r=track[n];x=r['x'];y=r['y'];im=f[y-40:y+40,x-40:x+40]
 t=Image.new('RGB',(100,100));t.paste(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)),(0,0));ImageDraw.Draw(t).text((0,81),str(n)+('' if r['detected'] else ' ?'),fill='white');tiles.append(t)
 if len(tiles)==120:
  s=Image.new('RGB',(1000,1200))
  for j,t in enumerate(tiles):s.paste(t,(j%10*100,j//10*100))
  s.save(p/f'10-track-{page}.jpg',quality=97);tiles=[];page+=1
if tiles:
 s=Image.new('RGB',(1000,((len(tiles)+9)//10)*100))
 for j,t in enumerate(tiles):s.paste(t,(j%10*100,j//10*100))
 s.save(p/f'10-track-{page}.jpg',quality=97)
(p/'10-track.json').write_text(json.dumps(track,indent=2)); print(len(track),page+1)
