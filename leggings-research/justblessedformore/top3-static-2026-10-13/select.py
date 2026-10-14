from pathlib import Path
import json,re,requests,concurrent.futures,hashlib
from bs4 import BeautifulSoup
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parent
BASE='https://leggings-ad-library.vercel.app/'
ads=json.loads((ROOT/'ads.json').read_text(encoding='utf-8'))
top=json.loads((ROOT/'top10.json').read_text(encoding='utf-8'))
prior=json.loads((ROOT.parent/'offer-refresh-2026-10-13/jobs.json').read_text(encoding='utf-8'))
prior_text=json.dumps([j['source'] for j in prior])
exclusions=[];selected=[];seen=set();shortfalls=[]
for fmt,t in sorted(top.items()):
 picked=[];brands=set()
 for rank,p in enumerate(t['picks'],1):
  a=ads[p['code']]; fid=(a.get('foreplay') or '').split('ad=')[-1]
  reason=None
  if fid and fid in prior_text: reason='Existing or in-progress earlier 30-ad batch (Foreplay ID)'
  elif a.get('src') and a['src'] in prior_text: reason='Existing source media URL'
  elif a['img'] in seen: reason='Same source image already selected in this batch'
  elif a['brand'].casefold() in brands: reason='Same brand already selected within this format'
  if reason: exclusions.append({'format':fmt,'rank':rank,'code':a['code'],'brand':a['brand'],'reason':reason});continue
  j={'key':fmt+'-'+str(len(picked)+1).zfill(2)+'-'+a['code'],'format':fmt,'format_name':t['format_name'],'dashboard_rank':rank,'source':a,'selection_notes':p,'status':'selected','cards':[]}
  selected.append(j);picked.append(j);seen.add(a['img']);brands.add(a['brand'].casefold())
  if len(picked)==3:break
 if len(picked)<3:shortfalls.append({'format':fmt,'name':t['format_name'],'selected':len(picked),'requested':3,'reason':'Dashboard recommendations exhausted without repeating sources or brands'})
(ROOT/'selection.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'exclusions.json').write_text(json.dumps(exclusions,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'shortfalls.json').write_text(json.dumps(shortfalls,ensure_ascii=False,indent=2),encoding='utf-8')
text=BeautifulSoup((ROOT/'landing-current.html').read_text(encoding='utf-8'),'html.parser')
for e in text(['script','style']):e.decompose()
(ROOT/'landing-current.txt').write_text(text.get_text('\n',strip=True),encoding='utf-8')
(ROOT/'originals').mkdir(exist_ok=True);(ROOT/'qa').mkdir(exist_ok=True);(ROOT/'images').mkdir(exist_ok=True)
def download(j):
 a=j['source']; urls=[BASE+'img/full/'+a['img']+'.webp'] if a['full'] else [a['src']]
 urls +=[BASE+'img/thumb/'+a['img']+'.webp']
 for url in urls:
  try:
   r=requests.get(url,timeout=45);r.raise_for_status();path=ROOT/'originals'/(j['key']+'.webp');path.write_bytes(r.content)
   with Image.open(path) as im:j['source_dimensions']=list(im.size)
   j['original']=str(path);j['download_url']=url;j['source_sha256']=hashlib.sha256(r.content).hexdigest();return j
  except Exception as e:err=str(e)
 j['status']='download_error';j['error']=err;return j
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:selected=list(pool.map(download,selected))
(ROOT/'selection.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')
for offset in range(0,len(selected),12):
 group=selected[offset:offset+12];sheet=Image.new('RGB',(1440,1440),'#eee');draw=ImageDraw.Draw(sheet)
 for i,j in enumerate(group):
  x=(i%4)*360;y=(i//4)*480;draw.text((x+7,y+7),j['key']+' '+j['source']['brand'][:23],fill='black')
  if j.get('original'):
   im=Image.open(j['original']).convert('RGB');im.thumbnail((350,440));sheet.paste(im,(x+(360-im.width)//2,y+32))
 sheet.save(ROOT/'qa'/('sources-'+str(offset//12+1)+'.jpg'))
print(json.dumps({'selected':len(selected),'cards':sum(j['source']['n_cards'] for j in selected),'shortfalls':shortfalls,'exclusions':exclusions},ensure_ascii=False,indent=2))
print('\n'.join(j['key']+' '+j['source']['brand']+' '+str(j['source']['n_cards'])+' cards' for j in selected))
