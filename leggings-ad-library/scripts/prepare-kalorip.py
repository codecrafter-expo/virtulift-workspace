"""Inventory supplied renders and create timestamped visual review sheets."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,math,subprocess
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT.parent/'.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders'
OUT=ROOT/'.audit/kalorip-review'
def one(path):
    key=path.stem.split('_')[0]; folder=OUT/key;folder.mkdir(parents=True,exist_ok=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
    duration=float(probe['format']['duration']); video=next(s for s in probe['streams'] if s['codec_type']=='video')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(path),'-vf','fps=1/3,scale=220:-2','-q:v','3',str(folder/'frame-%03d.jpg')],check=True)
    frames=sorted(folder.glob('frame-*.jpg'))
    for page in range(math.ceil(len(frames)/24)):
        subset=frames[page*24:(page+1)*24]; sheet=Image.new('RGB',(6*230,math.ceil(len(subset)/6)*425+40),'white');draw=ImageDraw.Draw(sheet)
        draw.text((10,10),path.name+' | every 3 seconds',fill='black')
        for i,p in enumerate(subset):
            im=Image.open(p);im.thumbnail((220,390));x=(i%6)*230;y=(i//6)*425+40
            sheet.paste(im,(x,y));draw.text((x,y+392),f'{(page*24+i)*3+1.5:.1f}s',fill='black')
        sheet.save(OUT/f'{key}-{page+1}.jpg',quality=90)
    return {'id':key,'sourceFile':str(path),'filename':path.name,'batch':path.parent.name,'duration':duration,'width':video['width'],'height':video['height'],'bytes':path.stat().st_size,'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),'reviewFrames':len(frames)}
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    paths=sorted(p for batch in ['top20_quality_v1','batch2_quality_v1'] for p in (SOURCE/batch).glob('*.mp4'))
    with ThreadPoolExecutor(max_workers=3) as pool: rows=list(pool.map(one,paths))
    (OUT/'inventory.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    print(json.dumps({'videos':len(rows),'minutes':sum(r['duration'] for r in rows)/60,'frames':sum(r['reviewFrames'] for r in rows)}))
