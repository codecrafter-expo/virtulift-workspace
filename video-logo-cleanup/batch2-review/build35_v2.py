import cv2,numpy as np,json,subprocess,shutil
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');B=Path('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal')
O=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7614212552402210079.mp4')
out=B/'renders/batch2_quality_v1/35_7614212552402210079_quality_v2.mp4';assert not out.exists()
a=cv2.VideoCapture(str(D/'35-input-frozen.mp4'));b=cv2.VideoCapture(str(O));ff=shutil.which('ffmpeg');p=subprocess.Popen([ff,'-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','pipe:0','-i',str(D/'35-input-frozen.mp4'),'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
records=[]
for n in range(571):
 ok,f=a.read();assert ok
 if 117<=n<=138:
  b.set(1,n+(20 if n>=128 else 0));ok,g=b.read();assert ok
  roi=g[507:530,245:340];gray=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY);ys,xs=np.where(gray>120);assert len(xs)>5
  x0,x1=int(xs.min()+245),int(xs.max()+245);y0,y1=int(ys.min()+507),int(ys.max()+507)
  mask=np.zeros((1280,720),np.uint8);mask[y0-2:y1+3,x0-2:x1+3]=255
  repaired=cv2.inpaint(g,mask,3,cv2.INPAINT_NS)
  alpha=np.zeros((1280,720),np.float32);cv2.ellipse(alpha,((x0+x1)//2,(y0+y1)//2),(30,30),0,0,360,1,-1);alpha=cv2.GaussianBlur(alpha,(21,21),4)[...,None]
  f=np.rint(f*(1-alpha)+repaired*alpha).astype(np.uint8);records.append({'frame':n,'bbox':[x0,y0,x1,y1]})
 p.stdin.write(f.tobytes())
p.stdin.close();assert p.wait()==0
(D/'35-v2-render.json').write_text(json.dumps({'output':str(out),'repaired':records,'mapping':'n<128: n; otherwise n+20','status':'candidate_unverified','credits_added':0},indent=2))

