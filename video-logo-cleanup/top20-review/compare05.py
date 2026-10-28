from pathlib import Path
import cv2,json,numpy as np
D=Path('video-logo-cleanup/top20-review');B=Path(json.loads((D/'paths.json').read_text())['output']);a=cv2.VideoCapture(str(B/'05_7572614249713831199_quality_v7.mp4'));b=cv2.VideoCapture(str(B/'05_7572614249713831199_quality_v8.mp4'));changed=[];n=0
while True:
 ok,x=a.read();ok2,y=b.read()
 if not ok:break
 assert ok2
 if not np.array_equal(x,y):changed.append(n)
 n+=1
(D/'05-v8-changed-frames.json').write_text(json.dumps(dict(frames=n,changed=changed,comparison='decoded BGR equality v7 to v8')));print(len(changed),changed[:5],changed[-5:])
