import json
rows=json.load(open('data/ads_over100.json'))
print(f"ads >=100 imp: {len(rows)}")
vids={}; imgs={}
for r in rows:
    if r['video_id']: vids.setdefault(r['video_id'],[]).append(r)
    else: imgs.setdefault(r['image_url'] or r['thumb'],[]).append(r)
print(f"unique video_ids: {len(vids)}   unique image assets: {len(imgs)}")
print(f"\n=== TOP 40 ADS BY SPEND ===")
print(f"{'spend':>7} {'imp':>7} {'ctr':>6} {'lpv':>5} {'atc':>4} {'ic':>3} {'p':>3} {'rev':>7} {'roas':>6} {'type':>5}  name")
for r in sorted(rows,key=lambda x:-x['spend'])[:40]:
    t='VID' if r['video_id'] else 'IMG'
    roas=r['rev']/r['spend'] if r['spend'] else 0
    print(f"${r['spend']:6,.0f} {r['impressions']:7,d} {r['ctr']:5.2f}% {r['lpv']:5d} {r['atc']:4d} {r['ic']:3d} {r['purch']:3d} ${r['rev']:6,.0f} {roas:5.2f}x {t:>5}  {r['ad_name'][:54]}")
print(f"\n=== SPEND / PERF: VIDEO vs IMAGE (>=100 imp) ===")
for lbl,sel in (('VIDEO',lambda r:bool(r['video_id'])),('IMAGE',lambda r:not r['video_id'])):
    s=[r for r in rows if sel(r)]
    sp=sum(r['spend'] for r in s); im=sum(r['impressions'] for r in s)
    lpv=sum(r['lpv'] for r in s); atc=sum(r['atc'] for r in s); ic=sum(r['ic'] for r in s)
    p=sum(r['purch'] for r in s); rev=sum(r['rev'] for r in s); cl=sum(r['clicks'] for r in s)
    print(f"  {lbl}: n={len(s):3d} ${sp:8,.0f} imp={im:7,d} ctr={100*cl/im if im else 0:.2f}% cpm=${1000*sp/im if im else 0:.2f} lpv={lpv:5d} atc={atc:4d} ic={ic:3d} p={p:3d} rev=${rev:7,.0f} roas={rev/sp if sp else 0:.2f}x")
    print(f"        atc/lpv={100*atc/lpv if lpv else 0:.1f}%  ic/atc={100*ic/atc if atc else 0:.1f}%  p/atc={100*p/atc if atc else 0:.1f}%  cpa=${sp/p if p else 0:.2f}")
print(f"\n=== UNIQUE BODY COPY (primary text) across >=100imp ads ===")
b={}
for r in rows: b.setdefault((r['body'] or '(empty)').strip(),[]).append(r)
print(f"  {len(b)} unique bodies")
for k,v in sorted(b.items(),key=lambda x:-sum(y['spend'] for y in x[1])):
    sp=sum(y['spend'] for y in v); p=sum(y['purch'] for y in v)
    print(f"\n  --- {len(v)} ads, ${sp:,.0f}, {p} purch ---")
    print(f"      {k[:400]}")
