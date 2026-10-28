from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'32_7504333083429145902_quality_v1.mp4'));boxes={r[0]:r[1:] for r in json.loads((D/'32-repairs.json').read_text())};items=[];detail=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f[350:950,70:560],cv2.COLOR_BGR2RGB));im.thumbnail((180,220));items.append((n,im))
 if n in boxes:
  x,y,w,h=boxes[n];im=Image.fromarray(cv2.cvtColor(f[max(0,y-15):y+h+15,x-20:x+w+20],cv2.COLOR_BGR2RGB)).resize((144,120));detail.append((n,im))
 n+=1
for typ,its,h in [('context',items,240),('detail',detail,140)]:
 for st in range(0,len(its),48):
  s=Image.new('RGB',(1440,h*((min(48,len(its)-st)+7)//8)));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(its[st:st+48]):s.paste(im,(k%8*180,k//8*h));dr.text((k%8*180,k//8*h+h-18),str(n),fill='white')
  s.save(D/f'32-v1-{typ}-{st}.jpg',quality=95)
