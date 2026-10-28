from pathlib import Path
import cv2,numpy as np,json,subprocess
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'25-input-frozen.mp4';out=B/'25_7633148574800317710_quality_v4.mp4';c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0;rows=[]
while True:
 ok,f=c.read()
 if not ok:break
 if 393<=n<=430:
  gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);top=cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8));cx=int(np.interp(n,[393,399,405,411,417,423,430],[206,188,182,188,195,203,221]));bb,gg,rr=cv2.split(f);roi=(top[830:855,cx-8:cx+9]>25)&(gray[830:855,cx-8:cx+9]>90)&(bb[830:855,cx-8:cx+9].astype(float)>rr[830:855,cx-8:cx+9]*.9);ys,xs=np.where(roi)
  if len(xs):
   x=int(xs.min()+cx-8);y=int(ys.min()+830);w=int(xs.max()-xs.min()+1);h=int(ys.max()-ys.min()+1);mask=np.zeros(gray.shape,np.uint8);mask[y-4:y+h+4,x-4:x+w+4]=255
   # Reconstruction follows garment shading; tiny border glyphs use only inward donors.
   if n<399:
    for yy in range(y-4,y+h+4):f[yy,x-1:x+w+4]=np.median(f[yy,x+w+5:x+w+13],axis=0)
   else:f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
   rows.append([n,x,y,w,h])
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;(D/'25-repairs.json').write_text(json.dumps(rows));print(n,len(rows),rows[:4],flush=True)
