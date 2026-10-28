import cv2,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(json.loads((D/'34-v1-render.json').read_text())['output']);items=[]
for n in list(range(95,171))+list(range(395,481)):
 c.set(1,n);ok,f=c.read();assert ok
 im=Image.fromarray(cv2.cvtColor(f[440:650,100:350],cv2.COLOR_BGR2RGB));items.append((n,im))
c.release()
for st in range(0,len(items),24):
 s=Image.new('RGB',(1500,920));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+24]):
  x=k%6*250;y=k//6*230;s.paste(im,(x,y));d.text((x,y+210),str(n),fill='white')
 s.save(D/f'34-v1-waist-{st}.jpg',quality=97)
