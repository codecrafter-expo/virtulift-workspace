from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
v1=json.loads((p/'10-pink-filtered.json').read_text());v2={r['frame']:r['hits'] for r in json.loads((p/'10-pink-v2.json').read_text())}
wins=[(0,58),(154,167),(210,279),(325,375),(390,650),(742,830),(1088,1225)]
track={}
for lo,hi in wins:
 anchors=[(r['frame'],max(r['hits'],key=lambda h:h[4])) for r in v1 if lo<=r['frame']<=hi]
 manual={55:(220,348),56:(223,343),154:(290,322),160:(237,327),258:(300,366),265:(300,365),275:(246,338),279:(238,349),342:(305,354),345:(305,425),348:(298,436),350:(293,389),352:(292,325),353:(292,310),354:(291,288),356:(280,292),817:(226,341),820:(217,339),1093:(121,400),1096:(131,391),1130:(164,408),1137:(180,409),1144:(170,409),1150:(188,399),1155:(215,413),1160:(213,408),1164:(230,398),1216:(178,391),1218:(168,388),1220:(162,386)}
 anchors=[a for a in anchors if a[0] not in manual]+[(n,[x-1,y-1,2,2,99]) for n,(x,y) in manual.items() if lo<=n<=hi]
 anchors.sort()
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
  s.save(p/f'10-track-v2-{page}.jpg',quality=97);tiles=[];page+=1
if tiles:
 s=Image.new('RGB',(1000,((len(tiles)+9)//10)*100))
 for j,t in enumerate(tiles):s.paste(t,(j%10*100,j//10*100))
 s.save(p/f'10-track-v2-{page}.jpg',quality=97)
(p/'10-track-v2.json').write_text(json.dumps(track,indent=2)); print(len(track),page+1)
