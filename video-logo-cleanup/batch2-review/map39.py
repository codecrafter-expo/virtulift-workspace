from pathlib import Path
import cv2
from PIL import Image,ImageDraw
D=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(D/'39-input-frozen.mp4'))
for st in range(0,72,12):
 s=Image.new('RGB',(1400,1110));dr=ImageDraw.Draw(s)
 for k,n in enumerate(range(st,st+12)):
  c.set(1,n);ok,f=c.read();assert ok
  im=Image.fromarray(cv2.cvtColor(f[600:950,200:550],cv2.COLOR_BGR2RGB));x=k%4*350;y=k//4*370;s.paste(im,(x,y));dr.text((x,y+350),str(n),fill='white')
 s.save(D/f'39-native-{st}.jpg',quality=98)
c.release()
