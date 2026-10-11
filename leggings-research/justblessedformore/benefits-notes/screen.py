from pathlib import Path
import sys,json,concurrent.futures,requests,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
MEDIA=ROOT/'reference-images';MEDIA.mkdir(exist_ok=True)
batch=sys.argv[1]; ads=json.loads((ROOT/'raw'/f'{batch}.json').read_text(encoding='utf-8'))['data']
def get(a):
 try:
  p=MEDIA/(a['id']+'.jpg')
  if not p.exists():
   r=requests.get(a['image'],timeout=30);r.raise_for_status();p.write_bytes(r.content)
  with Image.open(p) as im: im.verify()
  return dict(a,local_image='reference-images/'+p.name)
 except Exception: return None
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool: rows=[a for a in pool.map(get,ads) if a]
(ROOT/'raw'/f'{batch}-media.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for offset in range(0,len(rows),20):
 sheet=Image.new('RGB',(1800,1950),'#eee');d=ImageDraw.Draw(sheet)
 for j,a in enumerate(rows[offset:offset+20]):
  x,y=j%5*360,j//5*485
  im=Image.open(MEDIA/(a['id']+'.jpg')).convert('RGB');im.thumbnail((350,440))
  sheet.paste(im,(x+(360-im.width)//2,y))
  d.text((x+3,y+445),f"{offset+j+1:03d} {a.get('name')} {a.get('running_duration',{}).get('days')}d"[:35],font=font,fill='black')
 sheet.save(MEDIA/f'{batch}-sheet-{offset//20+1}.jpg')
print(batch,len(rows),'images')

