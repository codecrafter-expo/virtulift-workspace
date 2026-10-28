from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
p=Path('video-logo-cleanup/batch2-review');mapping=json.loads((p/'42-cut-map-full.json').read_text());r={a['frame']:a['bbox'] for a in json.loads((p/'42-mask-sequential.json').read_text())}
# Exclude detections on the hanging tag, shirt or background; keep confirmed printed marks.
for n in list(r):
 if not (281<=n<=296 or 314<=n<=319 or 495<=n<=551 or 798<=n<=832 or 1146<=n<=1184):r.pop(n)
# Manually bound small residuals at occlusion/turn boundaries.
r.update({829:[258,688,6,9],830:[242,675,6,9],831:[227,667,5,8],832:[216,657,5,7],1162:[271,660,4,5],1184:[262,666,4,7]})
(p/'42-masks-v2.json').write_text(json.dumps(r,indent=2))
out=p/'42-candidate-v2.mp4';assert not out.exists();c=cv2.VideoCapture(str(p/'42-input-frozen.mp4'));o=cv2.VideoCapture(str(p/'42-original-frozen.mp4'));originals={};needed={mapping[n]['original'] for n in range(1363) if any(a<=n<=b for a,b in [(270,340),(480,570),(790,980),(1130,1200)])}
j=0
while True:
 ok,f=o.read()
 if not ok:break
 if j in needed:originals[j]=f
 j+=1
o.release();proc=subprocess.Popen([shutil.which('ffmpeg'),'-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','pipe:0','-i',str(p/'42-input-frozen.mp4'),'-map','0:v','-map','1:a?','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
alpha=np.zeros((1024,576),np.float32);alpha[480:850,90:420]=1;alpha=cv2.GaussianBlur(alpha,(15,15),3)[...,None]
for n in range(1363):
 ok,f=c.read();assert ok
 if mapping[n]['original'] in originals and any(a<=n<=b for a,b in [(270,340),(480,570),(790,980),(1130,1200)]):
  q=originals[mapping[n]['original']].copy()
  if r.get(n):
   x,y,w,h=r[n];mask=np.zeros(q.shape[:2],np.uint8);mask[y-2:y+h+2,x-2:x+w+2]=255
   # Use nearby intact fabric, with a feather beyond the full logo footprint.
   x0=x-4;y0=y-4;x1=x+w+4;y1=y+h+4
   patch=q[y0:y1,x0:x1].copy();donor=q[y0:y1,x0+18:x1+18].copy()
   a=np.ones((y1-y0,x1-x0),np.float32);a[:2]=0;a[-2:]=0;a[:,:2]=0;a[:,-2:]=0;a=cv2.GaussianBlur(a,(5,5),0.8)[...,None]
   q[y0:y1,x0:x1]=np.rint(patch*(1-a)+donor*a).astype('uint8')
  f=np.rint(f*(1-alpha)+q*alpha).clip(0,255).astype('uint8')
 proc.stdin.write(f.tobytes())
c.release();proc.stdin.close();assert proc.wait()==0
print('Candidate rendered; export QA required')
