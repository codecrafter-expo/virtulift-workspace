from pathlib import Path
import json,cv2
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'09-original-frozen.mp4'));tiles=[]
for n in range(86):
 ok,f=c.read();assert ok
 im=Image.fromarray(cv2.cvtColor(f[440:700,160:440],cv2.COLOR_BGR2RGB));tiles.append((n,im))
for st in range(0,len(tiles),20):
 out=Image.new('RGB',(1400,1120));d=ImageDraw.Draw(out)
 for k,(n,im) in enumerate(tiles[st:st+20]):x=k%5*280;y=k//5*280;out.paste(im,(x,y));d.text((x,y+260),str(n),fill='white')
 out.save(D/f'09-held-original-{st}.jpg',quality=97)
