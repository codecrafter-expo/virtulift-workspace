from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'02-input-frozen.mp4';out=B/'02_7561198947209973022_quality_v2.mp4'
rows=json.loads((D/'02-boxes.json').read_text());boxes={n:[x,y,w,h] for n,x,y,w,h in rows if n!=198}
for n,(dx,dy) in {382:(7,5),383:(6,18),384:(0,15),388:(-9,-19),392:(10,6),395:(0,-14)}.items():boxes[n][0]+=dx;boxes[n][1]+=dy
(D/'02-repairs.json').write_text(json.dumps([[n,*v] for n,v in boxes.items()]))
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];x0=x-4;x1=x+w+5;y0=y-3;y1=y+h+9
  a=np.linspace(0,1,x1-x0+2)[1:-1][None,:,None]
  left=f[y0:y1,x0-1:x0].astype(float);right=f[y0:y1,x1:x1+1].astype(float);fill=left*(1-a)+right*a
  blend=np.ones((y1-y0,x1-x0,1));blend[0]=.25;blend[1]=.75;blend[-1]=.25;blend[-2]=.75;blend[:,0]*=.25;blend[:,1]*=.75;blend[:,-1]*=.25;blend[:,-2]*=.75
  f[y0:y1,x0:x1]=np.clip(fill*blend+f[y0:y1,x0:x1]*(1-blend),0,255).astype(np.uint8)
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;print(n,len(boxes))
