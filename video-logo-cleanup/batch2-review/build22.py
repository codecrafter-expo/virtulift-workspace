from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess
D=Path('video-logo-cleanup/batch2-review');im=Image.new('RGBA',(720,1280),(0,0,0,0));d=ImageDraw.Draw(im)
d.rounded_rectangle((75,520,645,680),radius=16,fill=(30,27,32,255))
# Match the source's bold serif lettering, scale, outline and line positions.
font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',38)
for text,y in [('MAJOR PRICE DROP TODAY',550),("ON L'AMOUR TUMMY",600),('CONTROL LEGGINGS',650)]:
    d.text((360,y),text,font=font,anchor='mm',fill='white',stroke_width=3,stroke_fill='black')
im.save(D/'22-caption-panel.png')
base=Path(r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\remove-halara-videos-934527\halara-logo-removal');old=base/'renders/batch2/22_7572387961954749727_clean.mp4';out=base/'renders/batch2_quality_v1/22_7572387961954749727_quality.mp4'
cmd=['ffmpeg','-y','-v','error','-threads','2','-i',str(old),'-i',str(D/'22-caption-panel.png'),'-filter_complex_threads','1','-filter_complex',"[0:v][1:v]overlay=0:0:enable='lt(n,118)':eof_action=repeat[v]",'-map','[v]','-map','0:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True);print('22 panel exported',flush=True)
