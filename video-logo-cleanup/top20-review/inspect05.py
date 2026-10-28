from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'05-input-frozen.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n==510:cv2.imwrite(str(D/'05-native-510.png'),f)
 if 70<=n<=140 or 370<=n<=570:
  im=Image.fromarray(cv2.cvtColor(f[260:750,100:620],cv2.COLOR_BGR2RGB));im.thumbnail((260,245));items.append((n,im))
 n+=1
for st in range(0,len(items),36):
 s=Image.new('RGB',(1560,265*((min(36,len(items)-st)+5)//6)));dr=ImageDraw.Draw(s)
 for k,(idx,im) in enumerate(items[st:st+36]):s.paste(im,(k%6*260,k//6*265));dr.text((k%6*260,k//6*265+245),str(idx),fill='white')
 s.save(D/f'05-rear-{st}.jpg',quality=97)
q=json.loads((D/'queue.json').read_text());r=next(x for x in q if x['number']==5);r['status']='inspection';r['findings']='1188 frames, 30 fps. Overview reviewed; rear waist detail inspection underway, no edit yet.';(D/'queue.json').write_text(json.dumps(q,indent=2))
