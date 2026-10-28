from pathlib import Path
import cv2,json,numpy as np,subprocess
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'05-input-frozen.mp4';out=B/'05_7572614249713831199_quality_v8.mp4'
ranges=[(107,140),(403,429),(433,513),(526,552)]
boxes={r[0]:r[1:5] for r in json.loads((D/'05-v6-candidates.json').read_text()) if any(a<=r[0]<=b for a,b in ranges)}
(D/'05-repairs.json').write_text(json.dumps([[n,*b] for n,b in sorted(boxes.items())]))
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n]
  if n==513:x-=3;y-=5;w+=6;h+=8
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);res=g.astype(float)-cv2.medianBlur(g,15).astype(float);mask=np.zeros(g.shape,np.uint8)
  mask[y:y+h,x+2:x+w-2]=(res[y:y+h,x+2:x+w-2]>(2 if n==513 else 6))*255
  mask=cv2.dilate(mask,np.ones((3,3),np.uint8));f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;print(n,len(boxes))
