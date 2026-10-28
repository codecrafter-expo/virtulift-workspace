from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'31-input-frozen.mp4';out=B/'31_7572403358045146423_quality_v5.mp4'
rows=[r for r in json.loads((D/'31-boxes.json').read_text()) if 29<=r[0]<=133 or 180<=r[0]<=197 or 324<=r[0]<=372 or 1055<=r[0]<=1089]
fix={63:[296,493,10,10],65:[296,496,7,7],66:[296,497,5,5],67:[296,497,5,5],323:[334,484,7,7],371:[357,486,8,5],1056:[337,499,10,7],1087:[279,503,7,7]}
boxes={r[0]:r[1:] for r in rows};fix.update({68:[294,491,12,12],69:[294,491,12,12],70:[294,491,12,12],71:[294,491,12,12],72:[293,491,13,12],323:[338,482,10,9],1086:[279,503,10,9]});boxes.update(fix);rows=[[n,*b] for n,b in sorted(boxes.items())];(D/'31-repairs.json').write_text(json.dumps(rows))
c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];pad=3
  if 62<=n<=74 or n>=1086 or 323<=n<=342 or 361<=n<=372:pad=1
  mask=np.zeros(f.shape[:2],np.uint8);mask[y-pad:y+h+pad,x-pad:x+w+pad]=255
  if 68<=n<=72:
   g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);top=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((9,9),np.uint8));m=((top>9)&(g>45)).astype(np.uint8)*255;roi=np.zeros_like(m);roi[491:504,291:308]=255;m &= roi;mask=cv2.dilate(m,np.ones((3,3),np.uint8))
  f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
  if 35<=n<=58 or 75<=n<=130 or 1067<=n<=1081:
   # Reconstruct each fabric row across the logo, preserving the horizontal waistband shading.
   l=x-6;r=x+w+6;t=y-4;b=y+h+4;orig=f[t:b,l:r].astype(np.float32)
   left=np.median(f[t:b,l-3:l],axis=1)[:,None,:];right=np.median(f[t:b,r:r+3],axis=1)[:,None,:]
   u=np.linspace(0,1,r-l)[None,:,None];patch=left*(1-u)+right*u
   a=np.ones((b-t,r-l),np.float32);a[:2]=np.array([0.33,0.67])[:,None];a[-2:]=np.array([0.67,0.33])[:,None];a[:,:2]*=np.array([0.33,0.67]);a[:,-2:]*=np.array([0.67,0.33]);f[t:b,l:r]=np.clip(orig*(1-a[:,:,None])+patch*a[:,:,None],0,255).astype(np.uint8)
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;print(n,len(rows))
