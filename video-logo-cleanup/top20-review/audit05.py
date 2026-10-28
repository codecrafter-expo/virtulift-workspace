from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'05_7572614249713831199_quality_v5.mp4'));boxes={r[0]:r[1:5] for r in json.loads((D/'05-repairs.json').read_text())};body=[];detail=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((180,320));body.append((n,im))
 if n in boxes:
  x,y,w,h=boxes[n];im=Image.fromarray(cv2.cvtColor(f[y-15:y+33,x-20:x+37],cv2.COLOR_BGR2RGB)).resize((171,144));detail.append((n,im))
 n+=1
for name,items,tw,th,count,cols in [('context',body,180,320,48,8),('detail',detail,171,144,48,8)]:
 for st in range(0,len(items),count):
  s=Image.new('RGB',(tw*cols,(th+20)*((min(count,len(items)-st)+cols-1)//cols)));dr=ImageDraw.Draw(s)
  for k,(idx,im) in enumerate(items[st:st+count]):s.paste(im,(k%cols*tw,k//cols*(th+20)));dr.text((k%cols*tw,k//cols*(th+20)+th),str(idx),fill='white')
  s.save(D/f'05-v5-{name}-{st}.jpg',quality=97)
print(n)
