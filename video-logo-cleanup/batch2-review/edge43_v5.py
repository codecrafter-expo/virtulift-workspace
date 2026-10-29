from pathlib import Path
import cv2
from PIL import Image
p=Path('video-logo-cleanup/batch2-review');c=cv2.VideoCapture(str(p/'43-candidate-v5.mp4'))
for n in range(57):
 ok,f=c.read()
 if n in [49,50,51,52,53,54,55,56]:Image.fromarray(cv2.cvtColor(f[450:560,430:550],cv2.COLOR_BGR2RGB)).resize((480,440)).save(p/f'43-v5-edge-{n}.png')

