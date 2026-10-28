"""Localized donor candidates for confirmed Video10 arm-boundary glyph remnants."""
from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
centers={277:(238,343,4,10),504:(239,366,3,5),1128:(199,397,5,10),1129:(197,393,5,8),1130:(195,389,4,7),1133:(197,392,5,8),1134:(197,394,5,10),1135:(197,394,5,10),1136:(197,394,5,10)}
c=cv2.VideoCapture(str(p/'10-combined-candidate-v1.mp4'));patches={};tiles=[]
for n,(x,y,rx,ry) in centers.items():
 c.set(1,n);ok,f=c.read();assert ok
 mask=np.zeros(f.shape[:2],np.uint8);cv2.ellipse(mask,(x,y),(rx,ry),0,0,360,255,-1)
 b,g,r=cv2.split(f);guard=(r.astype(float)-g>20)&(b.astype(float)-g>5)
 alpha=cv2.GaussianBlur(mask.astype(float)/255*guard,(5,5),.65)
 donor=np.roll(f,10,axis=1);out=np.clip(f*(1-alpha[:,:,None])+donor*alpha[:,:,None],0,255).astype(np.uint8)
 # Store only alpha and displacement; final export applies to original-generation candidate pixels.
 patches[str(n)]=alpha[y-18:y+18,x-14:x+14].astype(np.float32)
 t=Image.new('RGB',(480,260));d=ImageDraw.Draw(t)
 for k,im in enumerate([f,out]):t.paste(Image.fromarray(cv2.cvtColor(im[y-40:y+40,x-40:x+40],cv2.COLOR_BGR2RGB)).resize((240,240)),(k*240,0))
 d.text((0,241),str(n)+' export v1 | proposed donor',fill='white');tiles.append(t)
for start in range(0,len(tiles),3):
 s=Image.new('RGB',(480,260*len(tiles[start:start+3])))
 for j,t in enumerate(tiles[start:start+3]):s.paste(t,(0,j*260))
 s.save(p/f'10-boundary-repair-preview-{start}.png')
np.savez_compressed(p/'10-boundary-alpha-v1.npz',**patches)
(p/'10-boundary-plan-v1.json').write_text(json.dumps({'centers':centers,'donor_dx':-10,'status':'preview only, must inspect before export'},indent=2))
