"""Replace 5.1-9.1s with a reviewed Higgsfield phone-placement bridge."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parent
graph='[0:v]trim=end=5.1,setpts=PTS-STARTPTS[a];[1:v]fps=30,trim=duration=4,setpts=PTS-STARTPTS[b];[0:v]trim=start=9.1:end=30,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-y','-i','outputs/higgsfield-original.mp4','-i','repair/transition.mp4','-filter_complex',graph,'-map','[v]','-map','0:a:0','-t','30','-c:v','libx264','-preset','medium','-crf','16','-threads','4','-c:a','copy','-pix_fmt','yuv420p','-movflags','+faststart','outputs/assembled-source.mp4'],cwd=ROOT,check=True)
print(ROOT/'outputs/assembled-source.mp4')
