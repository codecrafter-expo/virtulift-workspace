from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
c=cv2.VideoCapture(str(p/'10-input-frozen.mp4')); marks=[]; tiles=[]; pages=0
for n in range(1569):
 ok,f=c.read();assert ok
 b,g,r=cv2.split(f)
 pink=((r.astype(float)>g.astype(float)*1.5)&(r.astype(float)>b.astype(float)*1.15)&(r>120)&(b.astype(float)>g.astype(float)*1.2)&(r.astype(float)-g.astype(float)>65)).astype('uint8')*255
 pink[:150]=0;pink[600:]=0
 support=cv2.morphologyEx(pink,cv2.MORPH_CLOSE,np.ones((19,19),np.uint8))
 support=cv2.erode(support,np.ones((5,5),np.uint8))
 residual=g.astype(float)-cv2.medianBlur(g,21).astype(float)
 bright=((residual>14)&(support>0)&(g>65)).astype('uint8')*255
 num,lab,stats,cent=cv2.connectedComponentsWithStats(bright)
 hits=[]
 for i in range(1,num):
  x,y,w,h,a=stats[i].tolist()
  if 3<=a<=300 and w<=22 and 3<=h<=30 and 40<x<530:
   if np.mean(pink[max(0,y-4):y+h+4,max(0,x-4):x+w+4]>0)>.55: hits.append([x,y,w,h,a])
 if hits:
  marks.append({'frame':n,'hits':hits})
  for x,y,w,h,a in hits:
   cx=x+w//2;cy=y+h//2
   crop=f[cy-40:cy+40,cx-40:cx+40]
   tile=Image.new('RGB',(100,100));tile.paste(Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)),(0,0));ImageDraw.Draw(tile).text((0,81),str(n),fill='white');tiles.append(tile)
   if len(tiles)==120:
    s=Image.new('RGB',(1000,1200))
    for j,t in enumerate(tiles):s.paste(t,(j%10*100,j//10*100))
    s.save(p/f'10-pink-v2-{pages}.jpg',quality=97);pages+=1;tiles=[]
if tiles:
 s=Image.new('RGB',(1000,((len(tiles)+9)//10)*100))
 for j,t in enumerate(tiles):s.paste(t,(j%10*100,j//10*100))
 s.save(p/f'10-pink-v2-{pages}.jpg',quality=97)
(p/'10-pink-v2.json').write_text(json.dumps(marks,indent=2))
print('frames',len(marks),'pages',pages+1)



