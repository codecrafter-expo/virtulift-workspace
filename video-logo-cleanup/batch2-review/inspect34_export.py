from pathlib import Path
import json,cv2
from PIL import Image,ImageDraw,ImageFont
D=Path('video-logo-cleanup/batch2-review')
c=cv2.VideoCapture(json.loads((D/'34-v1-render.json').read_text())['output']);items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((180,320));items.append((n,im));n+=1
c.release()
for st in range(0,len(items),40):
 s=Image.new('RGB',(1440,1700));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+40]):
  x=k%8*180;y=k//8*340;s.paste(im,(x,y));dr.text((x,y+320),str(n),fill='white')
 s.save(D/f'34-v1-context-{st}.jpg',quality=96)
print('All',len(items),'export frames extracted for review; not reviewed automatically.')
