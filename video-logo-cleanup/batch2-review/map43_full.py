from pathlib import Path
import cv2,numpy as np,json
p=Path('video-logo-cleanup/batch2-review')
def load(name):
 c=cv2.VideoCapture(str(p/name));a=[]
 while True:
  ok,f=c.read()
  if not ok:break
  a.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(144,256)))
 c.release();return np.array(a,dtype=np.float32)
a=load('43-input-frozen.mp4');b=load('43-original-frozen.mp4');out=[]
for n in range(len(a)):
 lo=n;hi=min(n+80,len(b));diff=abs(b[lo:hi]-a[n]).reshape(hi-lo,-1);diff.sort(axis=1);err=diff[:,:int(diff.shape[1]*.95)].mean(axis=1);j=int(err.argmin())+lo;out.append({'output':n,'original':j,'mae':float(err.min())})
(p/'43-cut-map-full.json').write_text(json.dumps(out,indent=2));print([(r['output'],r['original']) for i,r in enumerate(out) if i==0 or r['original']-r['output']!=out[i-1]['original']-out[i-1]['output']])

