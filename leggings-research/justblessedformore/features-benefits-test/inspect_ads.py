"""Download returned reference media and build numbered sheets for visual inspection."""
import concurrent.futures
import hashlib
import json
import sys
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / 'reference-images'
MEDIA.mkdir(exist_ok=True)
source = sys.argv[1] if len(sys.argv)>1 else 'foreplay-search-02.json'
batch = Path(source).stem
ads = json.loads((ROOT / source).read_text(encoding='utf-8'))['data']

def download(a):
    url = a.get('image')
    if not url:
        return None
    path = MEDIA / (a['id'] + '.jpg')
    try:
        if not path.exists():
            r=requests.get(url, timeout=35, headers={'User-Agent':'Research reference review (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'})
            r.raise_for_status()
            path.write_bytes(r.content)
        with Image.open(path) as im:
            im.verify()
        return dict(a, local_image=str(path.relative_to(ROOT)), image_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    except Exception as e:
        print('Media failure:',a['id'],type(e).__name__, flush=True)
        return None

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    downloaded=list(pool.map(download,ads))
unique=[]
seen=set()
for a in downloaded:
    if a and a['image_sha256'] not in seen:
        seen.add(a['image_sha256'])
        a['review_number']=len(unique)+1
        unique.append(a)
(ROOT/(batch+'-media.json')).write_text(json.dumps(unique, ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
for offset in range(0,len(unique),12):
    sheet=Image.new('RGB',(1600,1410),'#eeeeee')
    draw=ImageDraw.Draw(sheet)
    for j,a in enumerate(unique[offset:offset+12]):
        x,y=(j%4)*400,(j//4)*470
        im=Image.open(ROOT/a['local_image']).convert('RGB')
        im.thumbnail((392,425))
        sheet.paste(im,(x+(400-im.width)//2,y))
        label=f"{a['review_number']:03d} | {a.get('name','')} | {a.get('running_duration',{}).get('days','?')}d"
        draw.text((x+5,y+430),label[:43],font=font,fill='black')
    sheet.save(MEDIA/(batch+f'-sheet-{offset//12+1:02d}.jpg'),quality=93)
print('Downloaded',sum(a is not None for a in downloaded),'unique exact images',len(unique))
for a in unique:
    score=(a.get('content_filter') or {}).get('Features_and_Benefits',0)
    print(f"{a['review_number']:03d} | {a.get('name')} | {a['id']} | FB={score}")
