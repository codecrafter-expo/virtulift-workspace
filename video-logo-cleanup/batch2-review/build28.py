from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'28-input-frozen.mp4';out=B/'28_7560452769228934430_quality_v3.mp4';rows=[r for r in json.loads((D/'28-boxes.json').read_text()) if r[0]<=77 or 206<=r[0]<=226 or 270<=r[0]<=293];rows=[r for r in rows if r[0]!=62];rows += [[62,234,331,7,7],[78,218,328,6,5]];rows += [[n,x,y,9,7] for n,x,y in [(19,258,184),(20,260,194),(21,262,203),(22,263,211),(23,265,217),(24,266,223),(25,269,226),(26,272,228),(27,274,228),(28,276,229),(29,278,231)]];boxes={r[0]:r[1:] for r in rows};c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
ref=cv2.VideoCapture(str(src));_,rf=ref.read();rg=cv2.cvtColor(rf,cv2.COLOR_BGR2GRAY);protect=cv2.dilate((rg>130).astype(np.uint8),np.ones((5,5),np.uint8));protect[:185]=0;protect[239:]=0;protect[:,:150]=0;protect[:,430:]=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];mask=np.zeros(f.shape[:2],np.uint8);mask[y-4:y+h+4,x-4:x+w+4]=255
  if 18<=n<=31:
   original=f.copy();mask[protect>0]=0;f[protect>0]=np.median(f[245:260,250:300].reshape(-1,3),axis=0)
  if n>=290 or 206<=n<=208:
   mask[:]=0;mask[y-1:y+h+1,x-1:x+w+1]=255
  f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
  if 18<=n<=31:f[protect>0]=original[protect>0]
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;(D/'28-repairs.json').write_text(json.dumps(rows));print(n,len(rows))
