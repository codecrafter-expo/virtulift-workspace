from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'02_7561198947209973022_quality_v2.mp4'));boxes={r[0]:r[1:] for r in json.loads((D/'02-repairs.json').read_text())};items=[];detail=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((144,256));items.append((n,im))
 if n in boxes:
  x,y,w,h=boxes[n];im=Image.fromarray(cv2.cvtColor(f[y-22:y+h+22,x-28:x+w+28],cv2.COLOR_BGR2RGB));im=im.resize((144,108));detail.append((n,im))
 n+=1
for typ,its,h in [('context',items,276),('detail',detail,128)]:
 for st in range(0,len(its),64):
  s=Image.new('RGB',(1152,h*8));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(its[st:st+64]):s.paste(im,(k%8*144,k//8*h));dr.text((k%8*144,k//8*h+h-18),str(n),fill='white')
  s.save(D/f'02-v2-{typ}-{st}.jpg',quality=96)
print(n)
