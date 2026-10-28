from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path(__file__).parent;c=cv2.VideoCapture(str(D/'09-original-frozen.mp4'));tiles=[];rec=[]
keys=np.array([[0,237,590],[1,251,547],[2,267,518],[3,277,502],[4,286,490],[5,294,487],[6,307,489],[7,320,490],[8,331,489],[9,342,484],[10,355,476],[11,365,472],[12,377,467],[13,388,465],[14,399,465],[15,402,464],[16,403,461],[17,405,459],[18,409,457],[19,416,452],[20,429,449],[21,433,455],[22,425,468],[23,410,479],[24,395,495],[25,375,517],[26,352,541],[27,333,566],[28,311,593],[29,288,615],[30,283,620],[40,274,621],[49,280,630],[57,241,584],[63,238,583],[70,209,587],[78,219,580],[85,198,600]])
for n in range(86):
 ok,f=c.read();assert ok
 cx=int(np.interp(n,keys[:,0],keys[:,1]));cy=int(np.interp(n,keys[:,0],keys[:,2]));rx=29 if n<5 else 21;ry=35 if n==0 else (25 if n<5 else 17)
 # Early thin logo intersects the offer text. Defer that overlap to manual repair.
 if 9<=n<=23:continue
 g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);r=g[cy-ry:cy+ry,cx-rx:cx+rx];m=np.zeros(g.shape,np.uint8)
 local=(r>200).astype('uint8')*255
 if n>=24:local=(cv2.morphologyEx(r,cv2.MORPH_TOPHAT,np.ones((25,25),np.uint8))>45).astype('uint8')*255
 count,l,s,cen=cv2.connectedComponentsWithStats(local);ids=[i for i in range(1,count) if s[i,4]>4]
 if not ids:continue
 i=min(ids,key=lambda i:np.linalg.norm(cen[i]-[rx,ry]));local=(l==i).astype('uint8')*255;contours,_=cv2.findContours(local,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(local,contours,-1,255,-1);m[cy-ry:cy+ry,cx-rx:cx+rx]=local;m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=4)
 out=cv2.inpaint(f,m,5,cv2.INPAINT_NS);cv2.imwrite(str(D/f'09-held-v2-trial-{n}.png'),out)
 xx=cx-45;yy=cy-45;t=Image.fromarray(cv2.cvtColor(np.hstack([f[yy:yy+90,xx:xx+90],out[yy:yy+90,xx:xx+90]]),cv2.COLOR_BGR2RGB));tiles.append((n,t));rec.append({'frame':n,'center':[cx,cy],'mask_pixels':int((m>0).sum()),'status':'trial'})
for st in range(0,len(tiles),35):
 out=Image.new('RGB',(1260,550));d=ImageDraw.Draw(out)
 for k,(n,t) in enumerate(tiles[st:st+35]):x=k%7*180;y=k//7*110;out.paste(t,(x,y));d.text((x,y+90),str(n),fill='white')
 out.save(D/f'09-held-v2-trials-{st}.jpg',quality=97)
(D/'09-held-v2-trial-proposals.json').write_text(json.dumps(rec,indent=2)+'\n',newline='\n');print(len(rec))
