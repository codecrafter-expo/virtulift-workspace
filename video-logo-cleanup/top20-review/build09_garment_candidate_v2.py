from pathlib import Path
import json,cv2,numpy as np,subprocess
D=Path(__file__).parent;src=D/'09-input-frozen.mp4';out=D/'09-garment-candidate-v2.mp4';assert not out.exists()
repairs={}
for n in range(86):
 prefix='09-held-v9-trial' if n==0 or 9<=n<=25 else '09-held-v2-trial';p=D/f'{prefix}-{n}.png';assert p.exists();repairs[n]=p
for p in D.glob('09-rear-trial-*.png'):
 n=int(p.stem.split('-')[-1]);repairs[n]=p
for n in [215,216,217,230,231,232,233,269,274,548]:
 p=D/f'09-rear-v2-trial-{n}.png'
 if p.exists():repairs[n]=p
for n in [232,233]:repairs[n]=D/f'09-rear-edge-v6-{n}.png'
(D/'09-garment-candidate-v2-selection.json').write_text(json.dumps({str(k):v.name for k,v in sorted(repairs.items())},indent=2)+'\n',newline='\n')
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-video_track_timescale','15360','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
a=np.zeros((1024,576),np.float32);a[440:800,90:500]=1;a=cv2.GaussianBlur(a,(11,11),2)[:,:,None];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in repairs:
  r=cv2.imread(str(repairs[n]));assert r is not None
  if n<86:f=np.uint8(f*(1-a)+r*a)
  else:f=r
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0 and n==842;c.release()
print(json.dumps({'output':str(out),'frames':n,'status':'garment_candidate_only_caption_and_final_QA_unresolved'}))
