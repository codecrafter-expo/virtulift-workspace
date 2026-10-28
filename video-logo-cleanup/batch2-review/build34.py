import cv2,json,numpy as np,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path('video-logo-cleanup/batch2-review');src=D/'34-input-frozen.mp4';out=Path(json.loads((D/'paths.json').read_text())['output'])/'34_7575659858871979295_quality_v1.mp4'
assert not out.exists()
original=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7575659858871979295.mp4')
masks=json.loads((D/'34-garment-masks-v1.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',20)
lines=['me immediately calling my',"sis when Celeste L'Amour leggings",'dropped under $25']
w=int(max(font.getlength(t) for t in lines))+24
panel=Image.new('RGB',(w,86),(24,24,24));draw=ImageDraw.Draw(panel)
for j,t in enumerate(lines):draw.text((w/2,8+j*25),t,font=font,fill='white',anchor='mt',stroke_width=1,stroke_fill='black')
panel=np.array(panel)[:,:,::-1].copy();left=(576-w)//2
b=cv2.VideoCapture(str(src));o=cv2.VideoCapture(str(original));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','576x1024','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
# Decode original sequentially to avoid inaccurate seek and preserve established ten-frame cut.
for n in range(860):
 ok,f=b.read();assert ok
 if n==118:
  for _ in range(10):assert o.read()[0]
 ok,q=o.read();assert ok
 if str(n) in masks:
  x,y,x2,y2=masks[str(n)];m=np.zeros(q.shape[:2],np.uint8);m[y:y2,x:x2]=255;repaired=cv2.inpaint(q,m,3,cv2.INPAINT_NS)
  # Restore the original local cloth with a feathered edge, including earlier damaged patch.
  a=np.zeros(q.shape[:2],np.float32);a[520:590,160:225]=1;a=cv2.GaussianBlur(a,(15,15),3)[:,:,None]
  f=np.clip(f*(1-a)+repaired*a,0,255).astype(np.uint8)
 f[343:429,left:left+w]=panel
 if n in [0,130,420,460]:cv2.imwrite(str(D/f'34-candidate-{n}.png'),f)
 p.stdin.write(f.tobytes())
p.stdin.close();assert p.wait()==0;b.release();o.release()
(D/'34-v1-render.json').write_text(json.dumps({'output':str(out),'frames':860,'caption':lines,'font':'Arial Bold 20px approximates source sans serif','panel':[left,343,w,86],'status':'candidate_not_export_reviewed','credits_added':0},indent=2))
print(out)
