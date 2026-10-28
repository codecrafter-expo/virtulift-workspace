from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'32-input-frozen.mp4';out=B/'32_7504333083429145902_quality_v1.mp4';rows=[r for r in json.loads((D/'32-boxes.json').read_text()) if 831<=r[0]<=858];fix={834:[241,595,4,7],835:[242,594,4,6],855:[249,593,4,5],856:[248,594,4,5],857:[249,594,3,5]};boxes={r[0]:r[1:] for r in rows};boxes.update(fix);rows=[[n,*v] for n,v in sorted(boxes.items())];(D/'32-repairs.json').write_text(json.dumps(rows))
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];pad=2 if 836<=n<=854 else 1;mask=np.zeros(f.shape[:2],np.uint8);mask[y-pad:y+h+pad,x-pad:x+w+pad]=255;f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;print(n,len(rows))
