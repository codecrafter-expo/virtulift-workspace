import cv2,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review')
src=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7575659858871979295.mp4')
c=cv2.VideoCapture(str(src));items=[];records={}
for n in list(range(110,153))+list(range(398,485)):
 c.set(1,n+(10 if n>=118 else 0));ok,f=c.read();assert ok
 crop=f[515:580,155:235];g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY);mask=((g>95)&(g<235)).astype(np.uint8)
 count,lab,stats,cent=cv2.connectedComponentsWithStats(mask)
 boxes=[]
 for j in range(1,count):
  x,y,w,h,area=stats[j]
  if 2<=area<=65 and w<=12 and h<=15 and x>1 and x+w<79 and y>1 and y+h<64:
   boxes.append([int(x+155),int(y+515),int(w),int(h),int(area)])
 records[n]=boxes
 im=Image.fromarray(cv2.cvtColor(f[500:595,135:255],cv2.COLOR_BGR2RGB)).resize((240,190));d=ImageDraw.Draw(im)
 for x,y,w,h,a in boxes:d.rectangle(((x-135)*2,(y-500)*2,(x+w-135)*2,(y+h-500)*2),outline='red')
 items.append((n,im))
c.release()
for st in range(0,len(items),30):
 s=Image.new('RGB',(1440,1050));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+30]):
  x=k%6*240;y=k//6*210;s.paste(im,(x,y));d.text((x,y+190),str(n),fill='white')
 s.save(D/f'34-mask-proposals-{st}.jpg',quality=97)
(D/'34-mask-proposals.json').write_text(json.dumps(records,indent=2))

