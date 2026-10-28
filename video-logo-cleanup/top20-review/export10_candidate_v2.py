"""Export an explicitly unverified Video10 candidate for actual-export QA."""
from pathlib import Path
import json,subprocess,cv2,numpy as np
p=Path(__file__).parent;src=p/'10-input-frozen.mp4';out=p/'10-combined-candidate-v2.mp4'
assert not out.exists(),'Never overwrite an export'
plan=json.loads((p/'10-pink-mask-plan-v2.json').read_text());masks=np.load(p/'10-pink-masks-v2.npz');waist=np.load(p/'10-waist-candidate-v2.npz')
boundary=json.loads((p/'10-boundary-plan-v1.json').read_text());alphas=np.load(p/'10-boundary-alpha-v1.npz')
c=cv2.VideoCapture(str(src));log=open(p/'10-combined-render-v2.log','w')
cmd=['ffmpeg','-v','warning','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','pipe:0','-i',str(src),'-map','0:v:0','-map','1:a:0','-map_metadata','1','-c:v','libx264','-crf','12','-preset','slow','-pix_fmt','yuv420p','-video_track_timescale','15360','-c:a','copy','-movflags','+faststart',str(out)]
f=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log);count=0
try:
 while True:
  ok,im=c.read()
  if not ok:break
  key=str(count)
  if key in waist:im=waist[key].copy()
  if key in masks:
   r=plan['track'][key];x,y=r['x'],r['y'];mask=np.zeros(im.shape[:2],np.uint8);mask[y-30:y+30,x-25:x+25]=masks[key];im=cv2.inpaint(im,mask,3,cv2.INPAINT_NS)
  if key in alphas:
   x,y,rx,ry=boundary['centers'][key];alpha=np.zeros(im.shape[:2],float);alpha[y-18:y+18,x-14:x+14]=alphas[key];donor=np.roll(im,10,axis=1);im=np.clip(im*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
  f.stdin.write(im.tobytes());count+=1
finally:c.release();f.stdin.close()
code=f.wait();log.close();assert code==0 and count==1569,(code,count)
(p/'10-combined-export-v2.json').write_text(json.dumps({'output':str(out),'frames_written':count,'status':'candidate awaiting actual-export QA','pink_frames':len(masks.files),'waist_frames':len(waist.files),'remaining_source_review':'Other waist windows,343 faint point and opening tag; playback not verified'},indent=2))
print('candidate exported',count)
