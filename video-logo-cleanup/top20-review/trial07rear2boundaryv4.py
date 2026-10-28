"""Manual boundary repair candidate; retain original and previous trials."""
import cv2,json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
polys={
7534:[[204,744],[220,740],[219,750],[204,752]],
7535:[[217,742],[234,739],[233,749],[217,751]],
7536:[[235,739],[250,735],[249,745],[235,748]],
7537:[[250,734],[266,728],[264,739],[250,741]],
7538:[[265,728],[280,722],[278,734],[265,736]],
7539:[[278,722],[291,716],[290,726],[278,730]],
7540:[[289,716],[302,709],[300,719],[289,724]],
}
items=[]
for n,p in polys.items():
 f=cv2.imread(str(D/f'07-native-{n}.png'));mask=np.zeros(f.shape[:2],np.uint8);cv2.fillConvexPoly(mask,np.array(p,np.int32),255)
 # Same frame interior fabric donor avoids light-shirt contamination.
 alpha=cv2.GaussianBlur(mask,(3,3),.65).astype(float)/255
 donor=f.copy().astype(float)
 xa=min(x for x,y in p)-3;xb=max(x for x,y in p)+3
 for x in range(xa,xb+1):
  t=(x-xa)/(xb-xa)
  donor[:,x]=f[:,xa].astype(float)*(1-t)+f[:,xb].astype(float)*t
 e=np.clip(f*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
 cv2.imwrite(str(D/f'07-rear2-boundary-v4-{n}.png'),e)
 pair=np.hstack((f[690:765,190:330],e[690:765,190:330]))
 items.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((840,225))))
s=Image.new('RGB',(840,1750));d=ImageDraw.Draw(s)
for k,(n,im) in enumerate(items):s.paste(im,(0,k*250));d.text((0,k*250+225),f'{n} source / candidate',fill='white')
s.save(D/'07-rear2-boundary-v4-trial.png')
(D/'07-rear2-boundary-v4-polygons.json').write_text(json.dumps(polys,indent=2))
# Tiny partial immediately below the departing hand; candidate only.
f=cv2.imread(str(D/'07-native-7362.png'));m=np.zeros(f.shape[:2],np.uint8)
g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);bg=cv2.medianBlur(g,15)
m[702:709,292:304]=((g[702:709,292:304].astype(float)-bg[702:709,292:304])>6).astype(np.uint8)*255
m=cv2.dilate(m,np.ones((3,3),np.uint8));e=cv2.inpaint(f,m,3,cv2.INPAINT_NS)
cv2.imwrite(str(D/'07-rear2-boundary-v4-7362.png'),e)


