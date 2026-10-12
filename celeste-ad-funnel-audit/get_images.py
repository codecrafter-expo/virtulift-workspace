import json, urllib.request, hashlib, os
from pathlib import Path
rows=json.load(open('data/ads_over100.json'))
OUT=Path('media/image'); OUT.mkdir(parents=True,exist_ok=True)
imgs={}
for r in rows:
    if r['video_id']: continue
    u=r['image_url'] or r['thumb']
    if not u: continue
    k=hashlib.md5(u.encode()).hexdigest()[:10]
    e=imgs.setdefault(k,dict(url=u,ads=[],spend=0.0,imp=0,clicks=0,lpv=0,atc=0,ic=0,purch=0,rev=0.0,
                             names=[],bodies=set(),titles=set(),links=set()))
    e['ads'].append(r['ad_id']); e['names'].append(r['ad_name']); e['spend']+=r['spend']
    e['imp']+=r['impressions']; e['clicks']+=r['clicks']; e['lpv']+=r['lpv']; e['atc']+=r['atc']
    e['ic']+=r['ic']; e['purch']+=r['purch']; e['rev']+=r['rev']
    e['bodies'].add((r['body'] or '')[:160]); e['titles'].add(r['title'] or ''); e['links'].add(r['link'] or '')
ranked=sorted(imgs.items(),key=lambda x:-x[1]['spend'])
ok=0
for i,(k,e) in enumerate(ranked):
    e['rank']=i+1
    p=OUT/f"I{i+1:02d}_{k}.jpg"
    e['file']=str(p)
    if p.exists(): ok+=1; continue
    try:
        req=urllib.request.Request(e['url'],headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=60) as r: p.write_bytes(r.read())
        ok+=1
    except Exception as ex:
        e['err']=str(ex)[:90]; e['file']=None
    e['bodies']=sorted(e['bodies']); e['titles']=sorted(e['titles']); e['links']=sorted(e['links'])
for k,e in imgs.items():
    if isinstance(e['bodies'],set): e['bodies']=sorted(e['bodies'])
    if isinstance(e['titles'],set): e['titles']=sorted(e['titles'])
    if isinstance(e['links'],set): e['links']=sorted(e['links'])
json.dump(imgs,open('data/images.json','w'),indent=1)
print(f"image assets: {len(imgs)}  downloaded: {ok}")
print(f"\n{'rk':>3} {'spend':>7} {'imp':>7} {'ctr':>6} {'lpv':>5} {'atc':>4} {'p':>3}  name")
for k,e in ranked:
    ctr=100*e['clicks']/e['imp'] if e['imp'] else 0
    print(f"{e['rank']:3d} ${e['spend']:6,.0f} {e['imp']:7,d} {ctr:5.2f}% {e['lpv']:5d} {e['atc']:4d} {e['purch']:3d}  {e['names'][0][:50]}")
