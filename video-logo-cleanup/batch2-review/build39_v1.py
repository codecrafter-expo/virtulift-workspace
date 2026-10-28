from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
D=Path('video-logo-cleanup/batch2-review');B=Path('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal');src=D/'39-input-frozen.mp4';out=B/'renders/batch2_quality_v1/39_7593788472960372023_quality_v1.mp4';assert not out.exists()
records={r['frame']:r['bbox'] for r in json.loads((D/'39-mask-proposal.json').read_text())}
c=cv2.VideoCapture(str(src));p=subprocess.Popen([shutil.which('ffmpeg'),'-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','pipe:0','-i',str(src),'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for n in range(363):
 ok,f=c.read();assert ok
 if n in records:
  x,y,w,h=records[n];mask=np.zeros(f.shape[:2],np.uint8);mask[y-2:y+h+2,x-2:x+w+2]=255
  f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
 p.stdin.write(f.tobytes())
c.release();p.stdin.close();assert p.wait()==0
(D/'39-v1-render.json').write_text(json.dumps({'output':str(out),'method':'Small tracked NS inpaint, bbox plus two pixel antialias margin','frames':list(records),'status':'candidate_unverified','credits_added':0},indent=2))
