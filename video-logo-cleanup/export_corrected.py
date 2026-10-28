from pathlib import Path
import subprocess,numpy as np
D=Path(__file__).parent
for name in ['opening-6s','turn-32-37s']:
 fs=np.load(D/(name+'-v3-roi.npy'))
 p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','300x350','-r','30','-i','-','-an','-c:v','ffv1',str(D/(name+'-corrected-roi.mkv'))],stdin=subprocess.PIPE)
 p.communicate(fs.tobytes());assert p.returncode==0
cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-threads','2','-i',str(D/'leggings-logo-removed.mp4'),'-i',str(D/'opening-6s-corrected-roi.mkv'),'-i',str(D/'turn-32-37s-corrected-roi.mkv'),'-filter_complex',"[1:v]setpts=PTS-STARTPTS[r1];[0:v][r1]overlay=580:1050:enable='lt(t,6)':eof_action=pass[tmp];[2:v]setpts=PTS-STARTPTS+32/TB[r2];[tmp][r2]overlay=580:1050:enable='gte(t,32)*lt(t,37)':eof_action=pass[v]",'-map','[v]','-map','0:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(D/'leggings-logo-removed-corrected.mp4')]
subprocess.run(cmd,check=True);print('Final corrected export complete',flush=True)
