from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'05-input-frozen.mp4'));c.set(0,0);frames=[]
while True:
 ok,f=c.read()
 if not ok:break
 frames.append(f)
t=cv2.cvtColor(frames[510][394:412,236:253],cv2.COLOR_BGR2GRAY);rows=[];items=[]
for n in list(range(89,141))+list(range(400,553)):
 f=frames[n];g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);res=cv2.matchTemplate(g[385:435,165:290],t,cv2.TM_CCOEFF_NORMED);_,score,_,p=cv2.minMaxLoc(res);x,y=p[0]+165,p[1]+385;rows.append([n,x,y,17,18,round(score,3)])
 im=Image.fromarray(cv2.cvtColor(f[max(0,y-15):y+33,max(0,x-20):x+37],cv2.COLOR_BGR2RGB)).resize((171,144));items.append((n,score,im))
(D/'05-refined-candidates.json').write_text(json.dumps(rows))
for st in range(0,len(items),48):
 s=Image.new('RGB',(1368,984));dr=ImageDraw.Draw(s)
 for k,(n,score,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*171,k//8*164));dr.text((k%8*171,k//8*164+144),f'{n} {score:.2f}',fill='white')
 s.save(D/f'05-refined-track-{st}.jpg',quality=97)
