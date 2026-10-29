from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw
p=Path(__file__).parent;plan=json.loads((p/'10-pink-mask-plan-v2.json').read_text());c=cv2.VideoCapture(str(p/'10-combined-candidate-v2.mp4'));context=[];detail=[];cp=dp=0;n=0

def flush(tiles,cols,w,h,path):
 s=Image.new('RGB',(cols*w,((len(tiles)+cols-1)//cols)*h))
 for j,t in enumerate(tiles):s.paste(t,(j%cols*w,j//cols*h))
 s.save(path,quality=97)
while True:
 ok,f=c.read()
 if not ok:break
 t=Image.new('RGB',(180,340));t.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f,(180,320)),cv2.COLOR_BGR2RGB)),(0,0));ImageDraw.Draw(t).text((0,321),str(n),fill='white');context.append(t)
 if len(context)==48:flush(context,8,180,340,p/f'10-export-v2-context-{cp}.jpg');cp+=1;context=[]
 if str(n) in plan['track']:
  r=plan['track'][str(n)];x,y=r['x'],r['y'];t=Image.new('RGB',(100,100));t.paste(Image.fromarray(cv2.cvtColor(f[y-40:y+40,x-40:x+40],cv2.COLOR_BGR2RGB)),(0,0));ImageDraw.Draw(t).text((0,81),str(n),fill='white');detail.append(t)
  if len(detail)==120:flush(detail,10,100,100,p/f'10-export-v2-pink-{dp}.jpg');dp+=1;detail=[]
 n+=1
if context:flush(context,8,180,340,p/f'10-export-v2-context-{cp}.jpg')
if detail:flush(detail,10,100,100,p/f'10-export-v2-pink-{dp}.jpg')
print('decoded',n,'context pages',cp+1,'detail pages',dp+1)
