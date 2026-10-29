from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
p=Path('video-logo-cleanup/batch2-review');out=p/'43-candidate-v1.mp4';assert not out.exists();mp=json.loads((p/'43-cut-map-full.json').read_text());rows=json.loads((p/'43-mask-proposals.json').read_text());boxes={r['frame']:r['boxes'] for r in rows};orig={};c=cv2.VideoCapture(str(p/'43-original-frozen.mp4'));n=0
while True:
 ok,f=c.read()
 if not ok:break
 if 55<=n<=95:orig[n]=f
 n+=1
c.release();c=cv2.VideoCapture(str(p/'43-input-frozen.mp4'));log=(p/'43-render-v1.log').open('w');proc=subprocess.Popen([shutil.which('ffmpeg'),'-v','warning','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','pipe:0','-i',str(p/'43-input-frozen.mp4'),'-map','0:v','-map','1:a?','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE,stderr=log);n=0
alpha=np.zeros((1024,576),np.float32);alpha[420:590,330:515]=1;alpha=cv2.GaussianBlur(alpha,(15,15),3)[:,:,None]
while True:
 ok,f=c.read()
 if not ok:break
 if 55<=n<=95:f=np.clip(f*(1-alpha)+orig[mp[n]['original']]*alpha,0,255).astype('uint8')
 if 55<=n<=95 or 487<=n<=674:
  mask=np.zeros(f.shape[:2],np.uint8)
  for x,y,w,h in boxes[n]:
   if x<455:mask[y-3:y+h+4,x-3:x+w+4]=255
  f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 proc.stdin.write(f.tobytes());n+=1
proc.stdin.close();rc=proc.wait();log.close();assert rc==0;print('Rendered',n)
