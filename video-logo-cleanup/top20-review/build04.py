from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'04-input-frozen.mp4';out=B/'04_7575311573435092255_quality_v5.mp4'
boxes={r[0]:r[1:5] for r in json.loads((D/'04-candidates.json').read_text()) if 387<=r[0]<=404}
for n,x,y in [[360,326,425],[361,329,424],[362,331,423],[363,337,419],[364,340,419],[365,343,419],[366,351,419],[367,353,419],[368,358,419],[369,362,420],[370,365,423],[386,318,423],[405,343,423]]:boxes[n]=[x-5,y-3,10,6]
(D/'04-repairs.json').write_text(json.dumps([[n,*v] for n,v in sorted(boxes.items())]))
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];mask=np.zeros(f.shape[:2],np.uint8);mask[y-1:y+h+2,x-1:x+w+2]=255
  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);gm=cv2.medianBlur(g,7)
  for yy in range(y-1,y+h+2):
   xx0=x-1;xx1=x+w+2;left=f[yy,xx0-2].astype(float);right=f[yy,xx1+2].astype(float)
   if g[yy,xx0-2]>140 and g[yy,xx1+2]>140:continue
   if g[yy,xx0-2]>140:left=right
   if g[yy,xx1+2]>140:right=left
   for xx in range(xx0,xx1):
    if gm[yy,xx]>140:continue
    a=(xx-xx0+1)/(xx1-xx0+1);f[yy,xx]=left*(1-a)+right*a
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;print(n,len(boxes))
