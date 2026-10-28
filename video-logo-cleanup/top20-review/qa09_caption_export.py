from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'09-full-caption-candidate-v3.mp4'));groups={'held':[],'rear1':[],'rear2':[]};n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n<86:label='held';box=(90,430,500,800)
 elif 150<=n<=285:label='rear1';box=(150,540,320,650)
 elif 510<=n<=560:label='rear2';box=(150,530,300,640)
 else:n+=1;continue
 x,y,xx,yy=box;groups[label].append((n,Image.fromarray(cv2.cvtColor(f[y:yy,x:xx],cv2.COLOR_BGR2RGB))));n+=1
for label,tiles in groups.items():
 w,h=tiles[0][1].size;cols=3 if label=='held' else 6;rows=4 if label=='held' else 6;size=cols*rows
 for st in range(0,len(tiles),size):
  out=Image.new('RGB',(w*cols,(h+20)*rows));d=ImageDraw.Draw(out)
  for k,(idx,im) in enumerate(tiles[st:st+size]):x=k%cols*w;y=k//cols*(h+20);out.paste(im,(x,y));d.text((x,y+h),str(idx),fill='white')
  out.save(D/f'09-v3-export-detail-{label}-{st}.jpg',quality=97)
print(n,'frames decoded')
