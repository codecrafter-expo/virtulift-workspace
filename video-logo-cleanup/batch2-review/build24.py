from pathlib import Path
import cv2,numpy as np,json,subprocess
from PIL import Image,ImageDraw,ImageFont
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['base']);src=Path('C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/videos/7525637488191229215.mp4');out=B/'renders/batch2_quality_v1/24_7525637488191229215_quality_v4.mp4';base=D/'24-input-frozen.mp4'
rows=json.loads((D/'24-candidates.json').read_text());selected=[r for r in rows if ((65<=r[0]<=107) or (125<=r[0]<=146) or (490<=r[0]<=519) or (538<=r[0]<=559)) and 195<=r[1]<=275 and 390<=r[2]<=435];by={r[0]:r for r in selected}
# Near-silhouette partial glyphs that fail the surrounding-fabric detector.
manual={67: (222, 424, 4, 7), 68: (224, 422, 6, 9), 106: (213, 414, 3, 6), 125: (216, 420, 1, 3), 126: (217, 415, 4, 9), 145: (227, 414, 5, 9), 146: (227, 416, 4, 8), 490: (256, 405, 4, 9), 491: (256, 405, 5, 9), 492: (256, 404, 6, 10), 518: (234, 402, 6, 10), 519: (234, 404, 4, 8), 538: (238, 411, 1, 2), 539: (239, 404, 4, 10), 540: (240, 403, 6, 11), 558: (249, 403, 6, 12), 559: (249, 404, 5, 12), 560: (248, 406, 5, 10), 561: (247, 407, 4, 9)}
manual.update({int(k):v for k,v in json.loads((D/'24-far-boxes.json').read_text()).items()})
font=ImageFont.truetype('C:/Windows/Fonts/GOTHIC.TTF',40);proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','-','-i',str(base),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);cap=cv2.VideoCapture(str(src));i=0;n=0;record=[]
while True:
 ok,f=cap.read()
 if not ok:break
 if 28<=i<=44:i+=1;continue
 i+=1
 box=by.get(n)
 if n in manual:x,y,w,h=manual[n]
 elif box:_,x,y,w,h,a=box
 else:x=y=w=h=0
 if w:
  mask=np.zeros(f.shape[:2],np.uint8);mask[max(0,y-2):y+h+2,max(0,x-2):x+w+2]=255
  if n in manual:
   # Border frames: only the actual pale glyph, not the adjacent warm background.
   b,g,r=cv2.split(f);mask[(r.astype(float)>b.astype(float)*1.05)]=0
  if n in manual:
   for yy in np.flatnonzero(mask.any(axis=1)):
    xs=np.flatnonzero(mask[yy]);right=int(xs[-1]);f[yy,xs]=np.median(f[yy,right+1:right+8],axis=0).astype(np.uint8)
  else:f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
  record.append([n,x,y,w,h])
 if n<=72:
  im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));dr=ImageDraw.Draw(im);dr.rounded_rectangle((181,683,395,735),radius=5,fill=(28,29,33));dr.text((288,709),"L'Amour",font=font,anchor='mm',fill='white',stroke_width=1,stroke_fill='black');f=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
 if n==0:cv2.imwrite(str(D/'24-v4-preview.png'),f)
 proc.stdin.write(f.tobytes());n+=1
proc.stdin.close();assert proc.wait()==0
(D/'24-repairs.json').write_text(json.dumps(record));print('frames',n,'repairs',len(record),str(out),flush=True)

