import cv2
from PIL import Image,ImageDraw
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture('.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders/batch2_quality_v1/35_7614212552402210079_quality_v2.mp4');s=Image.new('RGB',(1200,1200));d=ImageDraw.Draw(s)
for k,n in enumerate(range(116,140)):
 c.set(1,n);ok,f=c.read();assert ok
 x=k%6*200;y=k//6*300;s.paste(Image.fromarray(cv2.cvtColor(f[440:640,200:400],cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+200),str(n),fill='white')
s.save(D/'35-v2-repair-review.jpg',quality=98)

