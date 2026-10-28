import json,subprocess
from pathlib import Path
base=Path(r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\remove-halara-videos-934527\halara-logo-removal')
work=Path('video-logo-cleanup/batch2-review');work.mkdir(exist_ok=True)
out=base/'renders'/'batch2_quality_v1';out.mkdir(exist_ok=True)
rows=[{'file':p.name,'status':'pending','findings':[]} for p in sorted((base/'renders'/'batch2').glob('*.mp4'))]
(work/'queue.json').write_text(json.dumps(rows,indent=2));(work/'paths.json').write_text(json.dumps({'base':str(base),'output':str(out)},indent=2))
# Keep existing editorial timing and exact audio; rebuild visuals from the higher-resolution source.
D=Path('video-logo-cleanup').resolve();old=base/'renders'/'batch2'/'21_7542540834751794462_clean.mp4'
cmd=['ffmpeg','-y','-v','error','-threads','2','-i',r'C:\Users\keita\Downloads\ssstik.io_1793141423978.mp4','-i',str(D/'opening-6s-corrected-roi.mkv'),'-i',str(D/'turn-32-37s-corrected-roi.mkv'),'-i',str(old),'-filter_complex_threads','1','-filter_complex',"[1:v]setpts=PTS-STARTPTS[r1];[0:v][r1]overlay=580:1050:enable='lt(t,6)':eof_action=pass[tmp];[2:v]setpts=PTS-STARTPTS+32/TB[r2];[tmp][r2]overlay=580:1050:enable='gte(t,32)*lt(t,37)':eof_action=pass[full];[full]split=2[a][b];[a]trim=end_frame=79,setpts=PTS-STARTPTS[a1];[b]trim=start_frame=98,setpts=PTS-STARTPTS[b1];[a1][b1]concat=n=2:v=1:a=0[v]",'-map','[v]','-map','3:a:0','-c:v','libx264','-threads','4','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out/'21_7542540834751794462_quality.mp4')]
(work/'21-command.json').write_text(json.dumps(cmd,indent=2));subprocess.run(cmd,check=True);print('21 rendered',flush=True)
