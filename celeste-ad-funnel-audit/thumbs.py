import json, urllib.request, hashlib
from pathlib import Path
OUT=Path('media/thumbs'); OUT.mkdir(parents=True,exist_ok=True)
rows=json.load(open('data/ads_over100.json'))
v=json.load(open('data/videos.json'))
# one thumb per unique video asset + per unique image asset
seen={}
for r in rows:
    key=('V',r['video_id']) if r['video_id'] else ('I',r['image_url'] or r['thumb'])
    e=seen.setdefault(key,dict(kind=key[0],spend=0.0,imp=0,clicks=0,lpv=0,atc=0,ic=0,purch=0,rev=0.0,
                               names=set(),thumb=r['thumb'],img=r['image_url'],bodies=set(),titles=set(),links=set(),
                               ctas=set(),camps=set(),vid=r['video_id'],created=r['created']))
    e['spend']+=r['spend']; e['imp']+=r['impressions']; e['clicks']+=r['clicks']; e['lpv']+=r['lpv']
    e['atc']+=r['atc']; e['ic']+=r['ic']; e['purch']+=r['purch']; e['rev']+=r['rev']
    e['names'].add(r['ad_name']); e['bodies'].add((r['body'] or '')[:200]); e['titles'].add(r['title'] or '')
    e['links'].add(r['link'] or ''); e['ctas'].add(r['cta'] or ''); e['camps'].add(r['campaign'])
    if not e['thumb']: e['thumb']=r['thumb']
ranked=sorted(seen.items(),key=lambda x:-x[1]['spend'])
ok=0
out={}
for i,(k,e) in enumerate(ranked):
    e['rank']=i+1
    url=e['img'] if (e['kind']=='I' and e['img']) else e['thumb']
    p=OUT/f"{e['kind']}{i+1:03d}.jpg"
    if not p.exists() and url:
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=60) as r: p.write_bytes(r.read())
        except Exception as ex: e['terr']=str(ex)[:80]
    if p.exists(): ok+=1; e['thumbfile']=str(p)
    for f in ('names','bodies','titles','links','ctas','camps'): e[f]=sorted(e[f])
    out[f"{e['kind']}{i+1:03d}"]=e
json.dump(out,open('data/assets.json','w'),indent=1)
print(f"unique creative assets (>=100 imp): {len(ranked)}  thumbs downloaded: {ok}")
print(f"  video assets: {sum(1 for _,e in ranked if e['kind']=='V')}  image assets: {sum(1 for _,e in ranked if e['kind']=='I')}")
