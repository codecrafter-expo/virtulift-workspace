from pathlib import Path
import json,cv2,subprocess
D=Path(__file__).parent
src=D/'07-input-frozen.mp4';out=Path(json.loads((D/'paths.json').read_text())['output'])/'07_7574625623411264798_quality_v1.mp4'
repairs={}
def add(prefix,frames=None):
 for p in D.glob(prefix+'-*.png'):
  tail=p.stem[len(prefix)+1:]
  if tail.isdigit() and (frames is None or int(tail) in frames):repairs[int(tail)]=p
add('07-tag-v10');add('07-held1-v3');add('07-held1-v5',range(1471,1491));add('07-held1-v7',range(1565,1575))
add('07-held2-v3');add('07-held2-v5',range(2427,2445));add('07-held2-v6',range(2462,2475));add('07-held2-manual-v2')
add('07-rear1-v10');add('07-rear1-v11',range(5056,5100));add('07-bend-v4');add('07-rear2-trial');add('07-rear2-v2',range(7372,7496));add('07-rear2-boundary-v4')
# Missing inputs must be explicit, never silently skip a whole repair group.
assert len(repairs)>700,(len(repairs),list(repairs)[:5])
assert 7318 in repairs and 7533 in repairs and 864 in repairs
(D/'07-export-selection.json').write_text(json.dumps({str(k):v.name for k,v in sorted(repairs.items())},indent=2)+'\n',newline='\n')
c=cv2.VideoCapture(str(src));cmd=['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-video_track_timescale','15360','-c:a','copy','-movflags','+faststart',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE);n=0
try:
 while True:
  ok,f=c.read()
  if not ok:break
  if n in repairs:
   f=cv2.imread(str(repairs[n]));assert f is not None and f.shape==(1280,720,3)
  p.stdin.write(f.tobytes());n+=1
  if n%1000==0:print('Encoded',n,flush=True)
finally:c.release();p.stdin.close()
assert p.wait()==0 and n==8140
print(json.dumps({'output':str(out),'frames':n,'repair_frames':len(repairs),'status':'exported_pending_final_QA'}),flush=True)
