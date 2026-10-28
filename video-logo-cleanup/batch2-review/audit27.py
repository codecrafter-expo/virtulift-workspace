from pathlib import Path
import cv2,json,shutil
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);out=B/'27_7590078999020211487_quality_v1.mp4';assert not out.exists();shutil.copyfile(D/'27-input-frozen.mp4',out);c=cv2.VideoCapture(str(out));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f[380:1130,120:560],cv2.COLOR_BGR2RGB));im.thumbnail((132,225));items.append((n,im));n+=1
for st in range(0,len(items),72):
 s=Image.new('RGB',(1056,245*((min(72,len(items)-st)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+72]):s.paste(im,(k%8*132,k//8*245));dr.text((k%8*132,k//8*245+226),str(n),fill='white')
 s.save(D/f'27-qa-{st}.jpg',quality=94)
print(len(items))
