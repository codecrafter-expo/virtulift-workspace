from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'25_7633148574800317710_quality_v4.mp4'));detail=[];context=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 375<=n<=445:
  im=Image.fromarray(cv2.cvtColor(f[790:880,155:260],cv2.COLOR_BGR2RGB)).resize((168,144));detail.append((n,im))
 else:
  im=Image.fromarray(cv2.cvtColor(f[600:1100,60:660],cv2.COLOR_BGR2RGB));im.thumbnail((168,144));context.append((n,im))
 n+=1
for typ,items in [('detail',detail),('context',context)]:
 for st in range(0,len(items),60):
  s=Image.new('RGB',(1008,164*((min(60,len(items)-st)+5)//6)));dr=ImageDraw.Draw(s)
  for k,(n,im) in enumerate(items[st:st+60]):
   x=k%6*168;y=k//6*164;s.paste(im,(x,y));dr.text((x,y+144),str(n),fill='white')
  s.save(D/f'25-v4-{typ}-{st}.jpg',quality=95)
print(len(detail),len(context))
