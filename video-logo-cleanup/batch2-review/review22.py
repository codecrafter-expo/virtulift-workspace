import cv2,subprocess,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');src=Path(r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\remove-halara-videos-934527\halara-logo-removal\renders\batch2\22_7572387961954749727_clean.mp4')
raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(src),'-vf','select=gte(n\,118),crop=540:460:140:430,scale=216:184','-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-']);a=np.frombuffer(raw,np.uint8).reshape(-1,184,216,3)
for start in range(0,len(a),60):
 sheet=Image.new('RGB',(1296,2040));draw=ImageDraw.Draw(sheet)
 for k,f in enumerate(a[start:start+60]):
  x=k%6*216;y=k//6*204;sheet.paste(Image.fromarray(f),(x,y));draw.text((x,y+185),f'f{118+start+k}',fill='white')
 sheet.save(D/f'22-garment-{start}.jpg')
print('frames',len(a),'sheets',(len(a)+59)//60,flush=True)
