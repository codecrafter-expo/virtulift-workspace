import cv2,numpy as np,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
for name in ['opening-6s','turn-32-37s']:
 raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(D/(name+'.mp4')),'-vf','crop=300:350:580:1050','-f','rawvideo','-pix_fmt','bgr24','-'])
 fs=np.frombuffer(raw,np.uint8).reshape(-1,350,300,3).copy();np.save(D/(name+'-roi.npy'),fs)
 for start in range(0,len(fs),60):
  out=Image.new('RGB',(1500,170*6));dr=ImageDraw.Draw(out)
  for k,f in enumerate(fs[start:start+60]):
   im=Image.fromarray(cv2.cvtColor(f[90:290],cv2.COLOR_BGR2RGB)).resize((150,100));x=k%10*150;y=k//10*170;out.paste(im,(x,y));dr.text((x,y+102),str(start+k),fill='white')
  out.save(D/(name+f'-all-{start}.jpg'))
 print(name,'cached',flush=True)
