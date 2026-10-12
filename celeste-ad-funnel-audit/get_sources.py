import json, urllib.request, urllib.parse, urllib.error, time
from pathlib import Path
env={}
for line in Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\.env").read_text().splitlines():
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
TOK=env['META_ACCESS_TOKEN']; GV=env.get('GRAPH_VERSION','v21.0')
rows=json.load(open('data/ads_over100.json'))
vids={}
for r in rows:
    if r['video_id']:
        v=vids.setdefault(r['video_id'],dict(video_id=r['video_id'],ads=[],spend=0.0,imp=0,purch=0,rev=0.0,atc=0,ic=0,lpv=0,clicks=0))
        v['ads'].append(r['ad_name']); v['spend']+=r['spend']; v['imp']+=r['impressions']
        v['purch']+=r['purch']; v['rev']+=r['rev']; v['atc']+=r['atc']; v['ic']+=r['ic']; v['lpv']+=r['lpv']; v['clicks']+=r['clicks']
print(f"unique videos: {len(vids)}")
ok=bad=0
for vid,v in vids.items():
    try:
        url=f"https://graph.facebook.com/{GV}/{vid}?fields=source,length,title,description,created_time,permalink_url,thumbnails&access_token={TOK}"
        with urllib.request.urlopen(url,timeout=60) as r: d=json.load(r)
        v['source']=d.get('source'); v['length']=d.get('length'); v['vtitle']=d.get('title')
        v['vdesc']=d.get('description'); v['created']=d.get('created_time'); v['permalink']=d.get('permalink_url')
        ok+=1
    except Exception as e:
        v['source']=None; v['err']=str(e)[:120]; bad+=1
print(f"source resolved: {ok}  failed: {bad}")
json.dump(vids,open('data/videos.json','w'),indent=1)
for vid,v in sorted(vids.items(),key=lambda x:-x[1]['spend'])[:12]:
    print(f"  ${v['spend']:7,.0f} len={v.get('length')} {str(v.get('vtitle'))[:40]:40s} src={'YES' if v.get('source') else 'NO '} {v['ads'][0][:34]}")
