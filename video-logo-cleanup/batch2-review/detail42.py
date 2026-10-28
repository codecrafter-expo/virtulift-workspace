from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');m=json.loads((p/'42-cut-map-full.json').read_text());c=cv2.VideoCapture(str(p/'42-original-frozen.mp4'));items=[]
for n in list(range(270,341,5))+list(range(480,571,5))+list(range(790,981,5))+list(range(1130,1201,5)):
 c.set(1,m[n]['original']);ok,f=c.read();assert ok
 items.append((n,Image.fromarray(cv2.cvtColor(f[600:850,100:350],cv2.COLOR_BGR2RGB))))
for st in range(0,len(items),20):
 s=Image.new('RGB',(1250,1080));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+20]):
  x=k%5*250;y=k//5*270;s.paste(im,(x,y));d.text((x,y+250),str(n),fill='white')
 s.save(p/f'42-original-waist-triage-{st}.jpg',quality=98)
