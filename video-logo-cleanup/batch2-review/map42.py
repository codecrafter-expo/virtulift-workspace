from pathlib import Path
import cv2,numpy as np,json
p=Path('video-logo-cleanup/batch2-review')
def load(name):
 c=cv2.VideoCapture(str(p/name));a=[]
 while True:
  ok,f=c.read()
  if not ok:break
  a.append(cv2.resize(cv2.cvtColor(f[:500],cv2.COLOR_BGR2GRAY),(72,62)))
 c.release();return np.array(a,dtype=np.float32)
a=load('42-input-frozen.mp4');b=load('42-original-frozen.mp4');out=[]
for n in range(len(a)):
 lo=n;hi=min(n+85,len(b));err=np.mean(abs(b[lo:hi]-a[n]),axis=(1,2));j=int(err.argmin())+lo;out.append({'output':n,'original':j,'mae':float(err.min())})
(p/'42-cut-map-proposal.json').write_text(json.dumps(out,indent=2));print(len(a),len(b));print([(r['output'],r['original'],r['mae']) for i,r in enumerate(out) if i==0 or r['original']-r['output']!=out[i-1]['original']-out[i-1]['output']])
