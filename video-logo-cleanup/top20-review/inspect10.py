from pathlib import Path
import json,hashlib,shutil,cv2
from PIL import Image,ImageDraw
D=Path(__file__).parent;B=Path(json.loads((D/'paths.json').read_text())['base']);src=B/'renders/top20/10_7442724689773858078_clean.mp4';dst=D/'10-input-frozen.mp4'
a=src.stat();assert a.st_size>0
assert not dst.exists(),'Frozen input exists; resume rather than overwrite'
shutil.copy2(src,dst);b=src.stat();assert(a.st_size,a.st_mtime_ns)==(b.st_size,b.st_mtime_ns)
h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
assert h(src)==h(dst)
c=cv2.VideoCapture(str(dst));fps=c.get(cv2.CAP_PROP_FPS);items=[];overview=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));items.append((n,im.resize((180,320))))
 if n%round(fps)==0:overview.append((n,im.resize((180,320))))
 n+=1
c.release()
for kind,seq in [('context',items),('overview',overview)]:
 for st in range(0,len(seq),48):
  out=Image.new('RGB',(1440,2040));d=ImageDraw.Draw(out)
  for k,(frame,im) in enumerate(seq[st:st+48]):x=k%8*180;y=k//8*340;out.paste(im,(x,y));d.text((x,y+320),str(frame),fill='white')
  out.save(D/f'10-{kind}-{st}.jpg',quality=95)
(D/'10-review-progress.json').write_text(json.dumps({'source':str(src),'frozen':str(dst),'sha256':h(dst),'frames':n,'fps':fps,'status':'source_review_in_progress','generated_context_frames':[0,n-1],'reviewed_context_frames':[],'playback':'unverified','credits_added':0},indent=2)+'\n',newline='\n');print('Prepared10',n,'frames',fps,flush=True)
