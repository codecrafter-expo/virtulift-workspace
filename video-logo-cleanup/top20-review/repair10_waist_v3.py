"""Candidate correction for the isolated native-reviewed waistband flash at343."""
from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent;c=cv2.VideoCapture(str(p/'10-input-frozen.mp4'));c.set(1,343);ok,f=c.read();assert ok
mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(161,585),(4,4),0,0,360,255,-1);out=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
old=np.load(p/'10-waist-candidate-v2.npz');frames={k:old[k] for k in old.files};frames['343']=out
np.savez_compressed(p/'10-waist-candidate-v3.npz',**frames)
s=Image.new('RGB',(640,340));d=ImageDraw.Draw(s)
for k,z in enumerate([f,out]):s.paste(Image.fromarray(cv2.cvtColor(z[545:625,121:201],cv2.COLOR_BGR2RGB)).resize((320,320)),(k*320,0))
d.text((0,321),'343 source | candidate',fill='white');s.save(p/'10-waist-343-repair-v3.png')
(p/'10-waist-repair-v3.json').write_text(json.dumps({'frame':343,'center':[161,585],'radii':[4,4],'method':'NS inpaint radius3','status':'candidate, not exported','inherited_frames':old.files},indent=2))
