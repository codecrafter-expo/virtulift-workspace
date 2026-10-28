import cv2,json
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review')
p=D/'34-review-progress.json';r=json.loads(p.read_text());r['source_context_reviewed']=[[0,859]];r['waist_detail_reviewed']=[[95,170],[395,490]];r['remaining']='Map exact glyph masks; compare aligned original for inherited patches; repair caption; export and review every exported frame, timing, audio and playback. No candidate exported yet.';r['findings'].append('Tail461-490 inspected at native crop: sleeve covers former logo; no further exposed glyph identified. Entire860-frame context reviewed at180x320, not native-resolution certification.');p.write_text(json.dumps(r,indent=2)+'\n')
source=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos\7575659858871979295.mp4')
for tag,path in [('original',source),('baseline',D/'34-input-frozen.mp4')]:
 c=cv2.VideoCapture(str(path))
 for n in [0,130,420,460]:
  c.set(1,n+(10 if tag=='original' and n>=118 else 0));ok,f=c.read();assert ok
  cv2.imwrite(str(D/f'34-{tag}-{n}.png'),f)
 c.release()
