from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'43-input-frozen.mp4'));fps=c.get(5);count=int(c.get(7));w=int(c.get(3));h=int(c.get(4));items=[]
for n in range(0,count,round(fps)):
 c.set(1,n);ok,f=c.read();assert ok
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((180,320));items.append((n,im))
c.release()
for st in range(0,len(items),40):
 s=Image.new('RGB',(1440,1700));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+40]):
  x=k%8*180;y=k//8*340;s.paste(im,(x,y));d.text((x,y+320),str(n),fill='white')
 s.save(D/f'43-overview-{st}.jpg',quality=95)
(D/'43-review-progress.json').write_text(json.dumps({'video':43,'status':'source_inspection','frames':count,'fps':fps,'dimensions':[w,h],'credits_added':0,'reviewed':[],'limitation':'Overview samples are triage, not all-frame review.'},indent=2))
print(count,fps,w,h)



