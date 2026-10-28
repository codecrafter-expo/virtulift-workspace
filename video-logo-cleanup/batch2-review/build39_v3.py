from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
D=Path('video-logo-cleanup/batch2-review');B=Path('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal');src=D/'39-input-frozen.mp4';out=B/'renders/batch2_quality_v1/39_7593788472960372023_quality_v3.mp4';assert not out.exists()
records={r['frame']:r['bbox'] for r in json.loads((D/'39-mask-proposal.json').read_text())}
records.update({54:[452,848,8,8],55:[458,848,8,8],56:[466,848,7,8],57:[472,847,7,8],58:[480,846,6,7],59:[485,846,5,7]})
c=cv2.VideoCapture(str(src));p=subprocess.Popen([shutil.which('ffmpeg'),'-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','pipe:0','-i',str(src),'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for n in range(363):
 ok,f=c.read();assert ok
 if n in records:
  x,y,w,h=records[n];mask=np.zeros(f.shape[:2],np.uint8);mask[y-2:y+h+2,x-2:x+w+2]=255
  if n>=54:
   mask[:]=0;mask[y-1:y+h+1,x-1:x+w+1]=255
   alpha=cv2.GaussianBlur(mask.astype(np.float32)/255,(3,3),0.6)[...,None]
   donor=f.copy();donor[y-3:y+h+3,x-3:x+w+3]=f[y-3:y+h+3,x+17:x+w+23]
   f=np.rint(f*(1-alpha)+donor*alpha).astype(np.uint8)
  else:
   f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 p.stdin.write(f.tobytes())
c.release();p.stdin.close();assert p.wait()==0
(D/'39-v3-render.json').write_text(json.dumps({'output':str(out),'method':'Small tracked NS inpaint, bbox plus two pixel antialias margin','frames':list(records),'status':'candidate_unverified','credits_added':0},indent=2))
