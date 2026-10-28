import cv2,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review')
O=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7614212552402210079.mp4')
a=cv2.VideoCapture(str(D/'35-input-frozen.mp4'));b=cv2.VideoCapture(str(O));s=Image.new('RGB',(1200,1520));d=ImageDraw.Draw(s)
for k,n in enumerate([105,115,120,127,128,135,145,155]):
 a.set(1,n);_,f=a.read();b.set(1,n+(20 if n>=128 else 0));_,g=b.read()
 for j,h in enumerate([f,g]):
  x=(k%2)*600+j*300;y=k//2*380;s.paste(Image.fromarray(cv2.cvtColor(h[360:640,160:460],cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+282),f'{n} '+('baseline' if j==0 else 'original'),fill='white')
s.save(D/'35-original-comparison.jpg',quality=97)
p=json.loads((D/'35-review-progress.json').read_text());p['reviewed']+=['All context frames 0-570 at 180x320','Native triage frames 30,60,90,120,128,135,210,240,450,480,520,550 at 300x280'];p['findings']=['Visible hard-edged dark circular repair at rear waistband in frames 120,128,135; comparing aligned original before replacement.'];p['limitation']='All context frames reviewed; native window review and playback pending.';(D/'35-review-progress.json').write_text(json.dumps(p,indent=2))
