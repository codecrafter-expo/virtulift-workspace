from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
p=Path('video-logo-cleanup/batch2-review');out=p/'43-candidate-v5.mp4';assert not out.exists();mp=json.loads((p/'43-cut-map-full.json').read_text());rows=json.loads((p/'43-mask-proposals.json').read_text());boxes={r['frame']:r['boxes'] for r in rows};orig={};c=cv2.VideoCapture(str(p/'43-original-frozen.mp4'));n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 53<=n<=95:orig[n]=f
 n+=1
c.release();c=cv2.VideoCapture(str(p/'43-input-frozen.mp4'));log=(p/'43-render-v5.log').open('w');proc=subprocess.Popen([shutil.which('ffmpeg'),'-v','warning','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','pipe:0','-i',str(p/'43-input-frozen.mp4'),'-map','0:v','-map','1:a?','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE,stderr=log);n=0
alpha=np.zeros((1024,576),np.float32);alpha[420:590,330:515]=1;alpha=cv2.GaussianBlur(alpha,(15,15),3)[:,:,None]
while True:
 ok,f=c.read()
 if not ok:break
 if 53<=n<=95:f=np.clip(f*(1-alpha)+orig[mp[n]['original']]*alpha,0,255).astype('uint8')
 if 53<=n<=95 or 487<=n<=674:
  mask=np.zeros(f.shape[:2],np.uint8)
  for x,y,w,h in boxes[n]:
   if x<490:mask[y-3:y+h+4,x-3:x+w+4]=255
  f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 if 50<=n<=53:
  # Interior fabric donor prevents background contamination at the silhouette.
  polygons={50:[(486,510),(490,509),(502,526),(497,528)],51:[(476,508),(481,507),(496,524),(489,527)],52:[(470,508),(475,506),(489,520),(485,525),(477,521)],53:[(460,508),(466,506),(478,516),(474,521),(463,518)]}
  m=np.zeros(f.shape[:2],np.float32);cv2.fillPoly(m,[np.array(polygons[n],np.int32)],1)
  m=cv2.GaussianBlur(m,(5,5),0.8)[:,:,None]
  donor=f.copy()
  for yy in np.flatnonzero(m[:,:,0].max(axis=1)>0):
   xx=np.flatnonzero(m[yy,:,0]>0);left=int(xx.min())
   color=np.median(f[yy,max(0,left-4):left],axis=0)
   donor[yy,xx]=color
  f=np.clip(f*(1-m)+donor*m,0,255).astype('uint8')
 proc.stdin.write(f.tobytes());n+=1
proc.stdin.close();rc=proc.wait();log.close();assert rc==0;print('Rendered',n)



