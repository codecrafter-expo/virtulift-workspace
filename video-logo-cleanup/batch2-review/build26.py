from pathlib import Path
import cv2,numpy as np,json,subprocess
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['output']);src=D/'26-input-frozen.mp4';out=B/'26_7672929075606113549_quality_v5.mp4';rows=json.loads((D/'26-boxes.json').read_text());fix={174:[151,700,9,7],191:[252,630,5,5],192:[253,628,5,5],193:[254,625,5,5]};rows=[([n]+fix[n] if n in fix else [n,x,y,w,h]) for n,x,y,w,h in rows];rows += [[201,255,632,5,5],[202,257,634,5,5],[203,260,635,5,5],[204,263,635,5,5],[205,267,634,5,5],[206,272,633,5,5],[207,279,631,4,4]];rows=[r for r in rows if r[0]<=200]+[[201,256,633,4,3],[202,259,635,4,3],[203,261,636,3,3]];boxes={r[0]:r[1:] for r in rows};c=cv2.VideoCapture(str(src));p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,setsar=1','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+faststart',str(out)],stdin=subprocess.PIPE);n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in boxes:
  x,y,w,h=boxes[n];mask=np.zeros(f.shape[:2],np.uint8);mask[y-3:y+h+3,x-3:x+w+3]=255
  if n<201:f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS)
  else:
   mask[:]=0;mask[y-1:y+h+1,x-1:x+w+1]=255;f=cv2.inpaint(f,mask,2,cv2.INPAINT_NS)
 p.stdin.write(f.tobytes());n+=1
p.stdin.close();assert p.wait()==0;(D/'26-repairs.json').write_text(json.dumps(rows));print(n)
