from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'04_7575311573435092255_quality_v5.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n>=349:
  im=Image.fromarray(cv2.cvtColor(f[375:475,270:390],cv2.COLOR_BGR2RGB)).resize((180,150));items.append((n,im))
 n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1440,1020));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*180,k//8*170));dr.text((k%8*180,k//8*170+150),str(n),fill='white')
 s.save(D/f'04-v5-detail-{st}.jpg',quality=97)
