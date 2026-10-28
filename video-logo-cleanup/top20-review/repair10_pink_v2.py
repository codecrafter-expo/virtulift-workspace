"""Prepare local Video10 pink-glyph mask candidates. Not acceptance evidence."""
from pathlib import Path
import cv2,numpy as np,json
from PIL import Image,ImageDraw
p=Path(__file__).parent
v1=json.loads((p/'10-track.json').read_text()); track=json.loads((p/'10-track-v2.json').read_text())
for n in list(track):
 if int(n)<=54 or 745<=int(n)<=816:
  if n in v1:track[n]=v1[n]
for n,x,y in [(817,160,379),(818,163,378),(819,165,377),(820,167,377)]: track[str(n)]={'x':x,'y':y,'detected':False}
for n in range(821,831):track.pop(str(n),None)
c=cv2.VideoCapture(str(p/'10-input-frozen.mp4')); masks={};tiles=[];page=0;changed=[]
for n in range(1569):
 ok,f=c.read();assert ok
 if str(n) not in track:continue
 x,y=track[str(n)]['x'],track[str(n)]['y'];b,g,r=cv2.split(f)
 pink=((r.astype(float)-g>65)&(b.astype(float)>g.astype(float)*1.2)).astype(np.uint8)*255
 support=cv2.morphologyEx(pink,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));support=cv2.erode(support,np.ones((3,3),np.uint8))
 residual=g.astype(float)-cv2.medianBlur(g,21).astype(float)
 roi=np.zeros(g.shape,np.uint8);cv2.ellipse(roi,(x,y),(13,22),0,0,360,255,-1)
 raw=((residual>8)&(g>65)&(support>0)&(roi>0)).astype(np.uint8)*255
 mask=cv2.dilate(raw,np.ones((3,3),np.uint8));mask[support==0]=0
 out=cv2.inpaint(f,mask,3,cv2.INPAINT_NS) if mask.any() else f
 if mask.any():masks[str(n)]=mask[y-30:y+30,x-25:x+25];changed.append(n)
 t=Image.new('RGB',(170,100))
 for col,im in enumerate([f,out]):t.paste(Image.fromarray(cv2.cvtColor(im[y-40:y+40,x-40:x+40],cv2.COLOR_BGR2RGB)),(col*85,0))
 ImageDraw.Draw(t).text((0,81),str(n),fill='white');tiles.append(t)
 if len(tiles)==60:
  s=Image.new('RGB',(1020,1000))
  for j,t in enumerate(tiles):s.paste(t,(j%6*170,j//6*100))
  s.save(p/f'10-pink-repair-v2-preview-{page}.jpg',quality=97);page+=1;tiles=[]
if tiles:
 s=Image.new('RGB',(1020,((len(tiles)+5)//6)*100))
 for j,t in enumerate(tiles):s.paste(t,(j%6*170,j//6*100))
 s.save(p/f'10-pink-repair-v2-preview-{page}.jpg',quality=97)
np.savez_compressed(p/'10-pink-masks-v2.npz',**masks)
(p/'10-pink-mask-plan-v2.json').write_text(json.dumps({'track':track,'changed_frames':changed,'pages':page+1,'status':'candidate previews require visual review; not exported'},indent=2))
print('masked',len(changed),'pages',page+1)
