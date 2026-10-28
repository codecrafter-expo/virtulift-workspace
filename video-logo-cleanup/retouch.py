import cv2,numpy as np,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
for name in ['opening-6s','turn-32-37s']:
 rows=json.loads((D/(name+'-detections.json')).read_text());c=cv2.VideoCapture(str(D/(name+'.mp4')))
 cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(D/(name+'-clean.mp4'))];p=subprocess.Popen(cmd,stdin=subprocess.PIPE);thumbs=[];stats=[];i=0
 while True:
  ok,f=c.read()
  if not ok:break
  roi=f[1050:1400,580:880].copy(); mask=np.zeros(roi.shape[:2],np.uint8)
  attached=(name=='opening-6s' and 116<=i<=128) or (name=='turn-32-37s' and 41<=i<=67)
  visible=not(name=='turn-32-37s' and (i<36 or i>108))
  if visible:
   for x,y,w,h in rows[i]:
    cv2.rectangle(mask,(x-580-2,y-1050-2),(x-580+w+2,y-1050+h+2),255,-1)
  if attached:
   mask[:]=0;b,g,r=cv2.split(roi.astype(float));white=((g-(b+r)/2>-24)&(g>90)).astype('uint8')*255
   opened=cv2.morphologyEx(white,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
   diff=cv2.subtract(white,opened)
   if name=='opening-6s':cx=np.interp(i,[116,120,125,128],[740,740,741,738]);cy=np.interp(i,[116,120,125,128],[1210,1219,1217,1212])
   else:cx=np.interp(i,[41,45,50,55,60,65,67],[724,699,679,680,688,705,714]);cy=np.interp(i,[41,45,50,55,60,65,67],[1257,1257,1251,1253,1259,1261,1263])
   win=np.zeros_like(mask);cv2.ellipse(win,(round(cx-580),round(cy-1050)),(12,17),0,0,360,255,-1)
   # Estimate the shirt hem from fabric on both sides of the logo.
   xx0=round(cx-580); yy0=round(cy-1050);pts=[]
   for dx in list(range(-25,-15))+list(range(16,26)):
    xx=xx0+dx
    if 0<=xx<white.shape[1]:
     ys=np.flatnonzero(white[max(0,yy0-35):yy0+12,xx]>0)
     if len(ys):pts.append((xx,int(ys[-1])+max(0,yy0-35)))
   if len(pts)>6:
    line=np.polyfit(np.array(pts)[:,0],np.array(pts)[:,1],1); yy,xx=np.indices(mask.shape);below=yy>(line[0]*xx+line[1]+1)
    mask=cv2.bitwise_and(white,win);mask[~below]=0;mask=cv2.dilate(mask,np.ones((5,5),np.uint8));mask[~below]=0
   else:
    mask=cv2.bitwise_and(diff,win);mask=cv2.dilate(mask,np.ones((5,5),np.uint8));mask[opened>0]=0
  if name=='opening-6s' and i in [144,145]:
   mask[:]=0
   if i==144:cv2.ellipse(mask,(171,170),(11,15),-20,0,360,255,-1)
   else:cv2.ellipse(mask,(172,167),(5,12),-20,0,360,255,-1)
  if mask.any():
   if attached:
    # Sample matching fabric below the logo, preventing white hem bleed.
    patch=np.roll(roi,-28,axis=0); alpha=cv2.GaussianBlur(mask,(3,3),.6).astype(float)/255
    roi=(roi*(1-alpha[:,:,None])+patch*alpha[:,:,None]).astype('uint8')
   else:roi=cv2.inpaint(roi,mask,4,cv2.INPAINT_TELEA)
   f[1050:1400,580:880]=roi
  p.stdin.write(f.tobytes());stats.append(int(np.count_nonzero(mask)))
  if i%5==0:
   im=Image.fromarray(cv2.cvtColor(f[1050:1350,580:880],cv2.COLOR_BGR2RGB)).resize((150,150));thumbs.append((i,im))
  i+=1
 p.stdin.close();p.wait();c.release();out=Image.new('RGB',(900,170*((len(thumbs)+5)//6)));dr=ImageDraw.Draw(out)
 for k,(i,im) in enumerate(thumbs):x=k%6*150;y=k//6*170;out.paste(im,(x,y));dr.text((x,y+150),str(i),fill='white')
 out.save(D/(name+'-review.jpg'));(D/(name+'-mask-counts.json')).write_text(json.dumps(stats));print(name,'done',flush=True)
