"""Inventory requested video folders and sample frames for audience-fit review."""
import json,subprocess,io,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]/'.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders'
DEST=OUT/'video-review';DEST.mkdir(exist_ok=True)
paths=sorted([* (ROOT/'top20_quality_v1').glob('*.mp4'),*(ROOT/'batch2_quality_v1').glob('*.mp4')],key=lambda p:int(p.name.split('_')[0]))
def inspect(p):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
    duration=float(meta['format']['duration']);rank=int(p.name.split('_')[0]);v=next(s for s in meta['streams'] if s['codec_type']=='video')
    times=[0,min(1,duration*.1),min(3,duration*.2),duration*.25,duration*.45,duration*.65,duration*.82,max(0,duration-1)]
    strip=Image.new('RGB',(1600,395),'#f2f1ed');draw=ImageDraw.Draw(strip)
    for i,t in enumerate(times):
        b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(p),'-frames:v','1','-vf','scale=196:348:force_original_aspect_ratio=decrease','-f','image2pipe','-vcodec','mjpeg','-threads','1','-'])
        im=Image.open(io.BytesIO(b));strip.paste(im,(i*200+(200-im.width)//2,25));draw.text((i*200+5,375),f'{t:.1f}s',fill='black')
    draw.text((5,5),f'VIDEO {rank:02d} | {p.name} | {duration:.1f}s',fill='black')
    strip.save(DEST/f'video-{rank:02d}.jpg')
    return {'rank':rank,'video_id':p.name.split('_')[1],'file_name':p.name,'path':str(p),'folder':p.parent.name,'duration_seconds':duration,'width':v['width'],'height':v['height'],'audio_present':any(s['codec_type']=='audio' for s in meta['streams']),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sample_times_seconds':times}
with ThreadPoolExecutor(max_workers=3) as pool: records=list(pool.map(inspect,paths))
(OUT/'video-inventory.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
for start in range(0,len(records),4):
    sheet=Image.new('RGB',(1600,395*len(records[start:start+4])),'white')
    for i,r in enumerate(records[start:start+4]):sheet.paste(Image.open(DEST/f"video-{r['rank']:02d}.jpg"),(0,i*395))
    sheet.save(DEST/f'overview-{start//4+1}.jpg')
print(json.dumps({'videos':len(records),'minutes':sum(r['duration_seconds'] for r in records)/60,'ranks':[r['rank'] for r in records]}))
