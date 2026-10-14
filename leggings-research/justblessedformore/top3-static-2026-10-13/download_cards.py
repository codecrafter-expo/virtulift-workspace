from pathlib import Path
import json,requests,concurrent.futures
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
s=json.loads((ROOT/'selection.json').read_text(encoding='utf-8'))
jobs=[]
for j in s:
 for i,c in enumerate(j['source']['cards'],1):
  jobs.append({'key':j['key']+'-card-'+str(i).zfill(2),'parent':j['key'],'source':c})
def get(j):
 p=ROOT/'originals'/(j['key']+'.webp');c=j['source'];error=None
 for u in [c.get('src'),'https://leggings-ad-library.vercel.app/img/thumb/'+c['thumb']+'.webp']:
  if not u:continue
  try:
   r=requests.get(u,timeout=15);r.raise_for_status();p.write_bytes(r.content)
   with Image.open(p) as im:j['dimensions']=list(im.size)
   j['original']=str(p);j['download_url']=u;return j
  except Exception as e:error=str(e)
 j['error']=error;return j
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:jobs=list(pool.map(get,jobs))
(ROOT/'cards.json').write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
for offset in range(0,len(jobs),12):
 group=jobs[offset:offset+12];sheet=Image.new('RGB',(1440,1440),'#eee');d=ImageDraw.Draw(sheet)
 for i,j in enumerate(group):
  x=i%4*360;y=i//4*480;d.text((x+5,y+5),j['key'],fill='black')
  if j.get('original'):
   im=Image.open(j['original']).convert('RGB');im.thumbnail((350,440));sheet.paste(im,(x+(360-im.width)//2,y+30))
 sheet.save(ROOT/'qa'/('cards-'+str(offset//12+1)+'.jpg'))
print(json.dumps({'cards':len(jobs),'errors':[j for j in jobs if 'error' in j]},indent=2))
