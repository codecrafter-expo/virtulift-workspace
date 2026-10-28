from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);c=cv2.VideoCapture(str(B/'05_7572614249713831199_quality_v8.mp4'));ns=list(range(102,122))+list(range(401,407))+list(range(426,436))+list(range(511,528))+list(range(533,541));items=[]
for n in ns:
 c.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=c.read()
 if ok:items.append((n,Image.fromarray(cv2.cvtColor(f[300:460,180:320],cv2.COLOR_BGR2RGB)).resize((210,240))))
for st in range(0,len(items),32):
 s=Image.new('RGB',(1680,1040));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+32]):s.paste(im,(k%8*210,k//8*260));d.text((k%8*210,k//8*260+240),str(n),fill='white')
 s.save(D/f'05-v8-boundary-{st}.jpg',quality=97)
