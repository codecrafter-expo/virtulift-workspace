"""Resume-safe packaging of generated mobile and desktop photographs."""
import json, shutil, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
jobs=json.loads((ROOT/'generation-jobs.json').read_text())
out=[]
for layout, folders in [('mobile',['records','records-logo-free']),('desktop',['records-desktop'])]:
    records={}
    for folder in folders:
        for f in sorted((ROOT/folder).glob('*.json')):
            j=json.loads(f.read_text()); records[j['key']]=j
    target=ROOT/('mobile-final' if layout=='mobile' else 'desktop-final'); target.mkdir(exist_ok=True)
    for key,j in records.items():
        src=Path(j['generatedPath']); dst=target/(key+'.png')
        if not dst.exists() or dst.read_bytes()!=src.read_bytes(): shutil.copyfile(src,dst)
        with Image.open(dst) as im:
            assert (im.width==im.height if layout=='mobile' else im.height>im.width),(key,im.size)
            assert 'A' not in im.getbands() or im.getchannel('A').getextrema()==(255,255),key
            dims=list(im.size)
        out.append({**j,'layout':layout,'file':str(dst),'dimensions':dims,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
(ROOT/'final-assets.json').write_text(json.dumps(out,indent=2))
for layout in ['mobile','desktop']:
    rows=[j for j in out if j['layout']==layout]
    sheet=Image.new('RGB',(1200,((len(rows)+5)//6)*230),'white'); draw=ImageDraw.Draw(sheet)
    for i,j in enumerate(rows):
        with Image.open(j['file']) as im:
            im.thumbnail((190,200)); x=(i%6)*200; y=(i//6)*230
            sheet.paste(im,(x+(190-im.width)//2,y+20)); draw.text((x,y),j['key'],fill='black')
    sheet.save(ROOT/(layout+'-final-contact.jpg'))
print('Packaged',len(out),'images;',len([j for j in out if j['layout']=='mobile']),'mobile;',len([j for j in out if j['layout']=='desktop']),'desktop')
