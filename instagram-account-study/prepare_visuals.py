"""Create eight evenly spaced visual samples for each saved video, independently of ASR."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageOps
from study import ROOT, read, save

def prepare(row):
    root=ROOT/'data'/'thebranding.ai'
    out=root/'review-sheets'/f"{row['rank']:03d}-{row['id']}.jpg"
    if out.exists(): return str(out)
    folder=root/'overview_frames'/row['id']
    folder.mkdir(parents=True,exist_ok=True)
    step=row['duration']/8
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(root/row['file']),'-vf',
        f"select=isnan(prev_selected_t)+gte(t-prev_selected_t\\,{step}),scale=360:-2",
        '-fps_mode','vfr','-frames:v','8','-q:v','3',str(folder/'%02d.jpg')],check=True,timeout=180)
    frames=sorted(folder.glob('*.jpg'))
    sheet=Image.new('RGB',(1440,1320),'#101419')
    draw=ImageDraw.Draw(sheet)
    for j,f in enumerate(frames):
        im=ImageOps.contain(Image.open(f),(354,630))
        x,y=j%4*360,j//4*660
        sheet.paste(im,(x+(360-im.width)//2,y+25))
        draw.text((x+5,y+5),f"#{row['rank']:03d} {row['id']} ~{j*step:.1f}s",fill='white')
    out.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(out,quality=88)
    return str(out)

if __name__=='__main__':
    m=read(ROOT/'data'/'thebranding.ai'/'manifest.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for path in pool.map(prepare,[r for r in m['videos'] if r['status']=='downloaded']):
            print(path,flush=True)
