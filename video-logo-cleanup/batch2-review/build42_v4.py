from pathlib import Path
import cv2,numpy as np,json,subprocess,shutil
p=Path('video-logo-cleanup/batch2-review');mapping=json.loads((p/'42-cut-map-full.json').read_text());r={a['frame']:a['bbox'] for a in json.loads((p/'42-mask-sequential.json').read_text())}
# Exclude detections on the hanging tag, shirt or background; keep confirmed printed marks.
for n in list(r):
 if not (281<=n<=296 or 314<=n<=319 or 495<=n<=554 or 798<=n<=832 or 1146<=n<=1184):r.pop(n)
# Manually bound small residuals at occlusion/turn boundaries.
r.update({552:[151,735,5,6],553:[149,738,4,6],554:[146,742,3,6],829:[258,680,6,9],830:[262,674,6,9],831:[266,670,5,8],832:[267,671,3,4],1162:[267,655,3,6],1184:[271,665,2,6]})
r[833]=[264,672,4,4]
(p/'42-masks-v4.json').write_text(json.dumps(r,indent=2))
out=p/'42-candidate-v4.mp4';assert not out.exists();c=cv2.VideoCapture(str(p/'42-input-frozen.mp4'));o=cv2.VideoCapture(str(p/'42-original-frozen.mp4'));originals={};needed={mapping[n]['original'] for n in range(1363) if any(a<=n<=b for a,b in [(270,340),(480,570),(790,980),(1130,1200)])}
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
   x,y,w,h=r[n];mask=np.zeros(q.shape[:2],np.uint8);mask[y-4:y+h+5,x-4:x+w+4]=255
   if n==833:
    mask[:]=0;mask[671:678,262:270]=255
   q=cv2.inpaint(q,mask,3,cv2.INPAINT_NS)
  f=np.rint(f*(1-alpha)+q*alpha).clip(0,255).astype('uint8')
 proc.stdin.write(f.tobytes())
c.release();proc.stdin.close();assert proc.wait()==0
print('Candidate rendered; export QA required')
