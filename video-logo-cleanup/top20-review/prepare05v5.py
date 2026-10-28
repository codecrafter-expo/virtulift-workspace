from pathlib import Path
import json,cv2
D=Path('video-logo-cleanup/top20-review');c=cv2.VideoCapture(str(D/'05-input-frozen.mp4'));rows={r[0]:r[1:5] for r in json.loads((D/'05-candidates.json').read_text())};c.set(cv2.CAP_PROP_POS_FRAMES,510);_,f=c.read();t=cv2.cvtColor(f[394:412,236:253],cv2.COLOR_BGR2GRAY)
for ns,roi in [(range(118,141),(230,392,288,435)),(range(403,406),(160,397,205,432)),([428,429,433,434],(220,392,269,432)),(range(536,553),(195,395,265,435))]:
 for n in ns:
  c.set(cv2.CAP_PROP_POS_FRAMES,n);_,f=c.read();g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);x0,y0,x1,y1=roi;_,score,_,p=cv2.minMaxLoc(cv2.matchTemplate(g[y0:y1,x0:x1],t,cv2.TM_CCOEFF_NORMED));rows[n]=[p[0]+x0,p[1]+y0,17,18]
(D/'05-manual-candidates.json').write_text(json.dumps([[n,*b] for n,b in sorted(rows.items())]))
p=D/'build05.py';s=p.read_text().replace('quality_v4.mp4','quality_v5.mp4').replace('05-candidates.json','05-manual-candidates.json').replace('ranges=[(107,117),(406,427),(435,513),(526,535)]','ranges=[(107,140),(403,429),(433,513),(526,552)]');a=s.index('  x0=x-7');b=s.index(' p.stdin.write',a);s=s[:a]+'''  g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);res=g.astype(float)-cv2.medianBlur(g,15).astype(float);mask=np.zeros(g.shape,np.uint8)
  mask[y:y+h,x+2:x+w-2]=(res[y:y+h,x+2:x+w-2]>8)*255
  mask=cv2.dilate(mask,np.ones((3,3),np.uint8));f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
'''+s[b:];p.write_text(s)
p=D/'audit05.py';p.write_text(p.read_text().replace('quality_v4.mp4','quality_v5.mp4').replace('05-v4-','05-v5-'))
