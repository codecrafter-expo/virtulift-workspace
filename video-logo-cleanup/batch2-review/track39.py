from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'39-input-frozen.mp4'));records=[];tiles=[]
keys=np.array([[0,412,705],[10,420,698],[20,439,715],[24,434,721],[30,404,716],[32,392,722],[36,379,760],[40,374,792],[44,387,830],[48,411,848],[50,426,852],[52,442,856],[53,449,855],[54,457,854],[55,462,854],[56,469,851]],float)
for n in range(57):
 ok,f=c.read();assert ok
 x=int(np.interp(n,keys[:,0],keys[:,1]));y=int(np.interp(n,keys[:,0],keys[:,2]));roi=f[y-9:y+10,x-9:x+10];g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY)
 count,lab,stats,cent=cv2.connectedComponentsWithStats((g>95).astype('uint8'))
 opts=[i for i in range(1,count) if 2<=stats[i,4]<=80]
 assert opts,(n,x,y)
 i=min(opts,key=lambda i:np.linalg.norm(cent[i]-[9,9]));xx,yy,w,h,area=stats[i];box=[int(x-9+xx),int(y-9+yy),int(w),int(h)];records.append({'frame':n,'bbox':box})
 tile=f[y-40:y+40,x-50:x+50].copy();bx,by,bw,bh=box;cv2.rectangle(tile,(bx-(x-50)-2,by-(y-40)-2),(bx-(x-50)+bw+1,by-(y-40)+bh+1),(0,0,255),1);tiles.append(Image.fromarray(cv2.cvtColor(tile,cv2.COLOR_BGR2RGB)).resize((200,160)))
for st in range(0,57,30):
 s=Image.new('RGB',(1200,900));dr=ImageDraw.Draw(s)
 for k,im in enumerate(tiles[st:st+30]):
  x=k%6*200;y=k//6*180;s.paste(im,(x,y));dr.text((x,y+160),str(st+k),fill='white')
 s.save(D/f'39-mask-proposal-{st}.jpg',quality=97)
(D/'39-mask-proposal.json').write_text(json.dumps(records,indent=2))
