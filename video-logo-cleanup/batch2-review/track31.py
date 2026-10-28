from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'31-input-frozen.mp4'));items=[];rows=[];n=0
anchors=[(27,400,500),(35,433,491),(40,478,481),(45,500,479),(50,430,480),(55,350,489),(60,305,511),(70,300,510),(78,330,510),(80,355,507),(85,445,507),(90,512,484),(95,529,481),(100,513,480),(105,485,485),(110,455,466),(115,437,467),(120,402,467),(125,376,467),(135,335,468),(175,370,495),(180,350,504),(185,350,509),(190,330,518),(200,310,530),(310,370,500),(328,380,500),(335,400,490),(340,440,472),(345,480,465),(350,505,458),(355,500,458),(360,430,470),(365,390,480),(375,370,490),(1055,300,500),(1065,280,500),(1070,335,500),(1075,318,510),(1080,320,505),(1085,320,500),(1095,310,500)]
while True:
 ok,f=c.read()
 if not ok:break
 if 27<=n<=138 or 175<=n<=200 or 310<=n<=375 or 1055<=n<=1095:
  cx=int(np.interp(n,[a[0] for a in anchors],[a[1] for a in anchors]));cy=int(np.interp(n,[a[0] for a in anchors],[a[2] for a in anchors]));g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);t=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8));mask=((t>20)&(g>75)).astype(np.uint8)*255;roi=np.zeros_like(mask);roi[cy-55:cy+56,cx-80:cx+81]=255;mask &=roi;ct,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cand=[]
  for co in ct:
   x,y,w,h=cv2.boundingRect(co)
   if not(2<=w<=40 and 2<=h<=16):continue
   cand.append((-float(t[y:y+h,x:x+w].max())+0.3*np.hypot(x+w/2-cx,y+h/2-cy),[n,x,y,w,h]))
  if cand:
   r=min(cand)[1];rows.append(r);_,x,y,w,h=r;cv2.rectangle(f,(x-2,y-2),(x+w+2,y+h+2),(0,0,255),1)
  im=Image.fromarray(cv2.cvtColor(f[cy-50:cy+50,cx-65:cx+65],cv2.COLOR_BGR2RGB)).resize((156,120));items.append((n,im))
 n+=1
for st in range(0,len(items),48):
 s=Image.new('RGB',(1248,140*((min(48,len(items)-st)+7)//8)));dr=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+48]):s.paste(im,(k%8*156,k//8*140));dr.text((k%8*156,k//8*140+122),str(n),fill='white')
 s.save(D/f'31-track3-{st}.jpg',quality=95)
(D/'31-boxes.json').write_text(json.dumps(rows));print(len(rows))
