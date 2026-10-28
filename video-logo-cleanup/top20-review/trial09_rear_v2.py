from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'09-input-frozen.mp4'));records=[];tiles=[]
for n in range(561):
 ok,f=c.read();assert ok
 if not (164<=n<=280 or 528<=n<=552):continue
 x0,x1,y0,y1=(185,275,575,607) if n<300 else (180,225,558,582)
 g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);roi=g[y0:y1,x0:x1];hat=cv2.morphologyEx(roi,cv2.MORPH_TOPHAT,np.ones((9,9),np.uint8));mask=((hat>15)&(roi>145)).astype('uint8')*255
 count,labels,stats,centroids=cv2.connectedComponentsWithStats(mask)
 cand=[i for i in range(1,count) if 1<=stats[i,4]<=90]
 if not cand:continue
 i=max(cand,key=lambda i:stats[i,4]);m=np.zeros(g.shape,np.uint8);m[y0:y1,x0:x1]=(labels==i).astype('uint8')*255;m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=2)
 edited=cv2.inpaint(f,m,3,cv2.INPAINT_NS);cx,cy=centroids[i];cx+=x0;cy+=y0
 records.append({'frame':n,'center':[float(cx),float(cy)],'area':int(stats[i,4]),'status':'proposal_not_accepted'})
 x=int(cx)-35;y=int(cy)-30
 before=f[y:y+60,x:x+70];after=edited[y:y+60,x:x+70];tile=Image.fromarray(cv2.cvtColor(np.hstack([before,after]),cv2.COLOR_BGR2RGB)).resize((280,120));tiles.append((n,tile))
 cv2.imwrite(str(D/f'09-rear-v2-trial-{n}.png'),edited)
for st in range(0,len(tiles),35):
 out=Image.new('RGB',(1400,980));d=ImageDraw.Draw(out)
 for k,(n,im) in enumerate(tiles[st:st+35]):
  x=k%5*280;y=k//5*140;out.paste(im,(x,y));d.text((x,y+120),str(n),fill='white')
 out.save(D/f'09-rear-v2-trials-{st}.jpg',quality=97)
(D/'09-rear-v2-trial-proposals.json').write_text(json.dumps(records,indent=2)+'\n',newline='\n');print(len(records),'proposals; not accepted')
