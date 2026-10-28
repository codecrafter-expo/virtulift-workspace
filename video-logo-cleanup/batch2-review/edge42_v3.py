from pathlib import Path
import cv2
from PIL import Image,ImageDraw
p=Path('video-logo-cleanup/batch2-review');ns=[269,270,340,341,479,480,570,571,789,790,832,833,834,835,980,981,1129,1130,1200,1201];c=cv2.VideoCapture(str(p/'42-candidate-v3.mp4'));items=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in ns:items.append((n,Image.fromarray(cv2.cvtColor(f[450:870,70:440],cv2.COLOR_BGR2RGB))))
 n+=1
for st in range(0,len(items),10):
 s=Image.new('RGB',(1850,880));d=ImageDraw.Draw(s)
 for k,(n,im) in enumerate(items[st:st+10]):
  x=k%5*370;y=k//5*440;s.paste(im,(x,y));d.text((x,y+420),str(n),fill='white')
 s.save(p/f'42-v3-boundaries-{st}.jpg',quality=98)
