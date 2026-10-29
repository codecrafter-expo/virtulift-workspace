from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');mp=json.loads((p/'43-cut-map-full.json').read_text()); want={mp[n]['original']:n for n in [50,55,60,70,85,95,97,98,486,487,488,490,540,670,671,672,673,674]}; c=cv2.VideoCapture(str(p/'43-original-frozen.mp4'));n=0;items=[]
while True:
 ok,f=c.read()
 if not ok:break
 if n in want:items.append((want[n],Image.fromarray(cv2.cvtColor(f[390:680,160:510],cv2.COLOR_BGR2RGB))))
 n+=1
s=Image.new('RGB',(1750,1240));d=ImageDraw.Draw(s)
for k,(n,im) in enumerate(items):
 x=k%5*350;y=k//5*310;s.paste(im,(x,y));d.text((x,y+290),str(n),fill='white')
s.save(p/'43-original-triage.jpg',quality=97)
