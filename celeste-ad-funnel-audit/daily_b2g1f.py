import json, urllib.request, urllib.parse, time
from pathlib import Path
env={}
for line in Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\.env").read_text().splitlines():
    line=line.strip()
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); env[k.strip()]=v.strip()
TOK=env['META_ACCESS_TOKEN']; ACCT=env['META_AD_ACCOUNT_ID']; GV=env.get('GRAPH_VERSION','v21.0')

rows=json.load(open('data/ads_over100.json'))
b2=[r['ad_id'] for r in rows if 'b2g1f' in (r['link'] or '')]
print(f"ads pointing at the SOLD-OUT b2g1f PDP: {len(b2)}")
print(f"  their lifetime spend: ${sum(r['spend'] for r in rows if r['ad_id'] in b2):,.2f}")

# daily insights filtered to those ads
flt=json.dumps([{"field":"ad.id","operator":"IN","value":b2}])
url=f"https://graph.facebook.com/{GV}/{ACCT}/insights?"+urllib.parse.urlencode({
 'level':'ad','date_preset':'maximum','time_increment':1,'limit':500,
 'fields':'date_start,spend,impressions,actions,action_values','filtering':flt,
 'action_attribution_windows':json.dumps(['7d_click','1d_view']),'access_token':TOK})
out=[]
while url:
    with urllib.request.urlopen(url,timeout=120) as r: d=json.load(r)
    out.extend(d.get('data',[])); url=d.get('paging',{}).get('next')
agg={}
for r in out:
    k=r['date_start']
    a=agg.setdefault(k,dict(spend=0,imp=0,atc=0,ic=0,p=0,rev=0))
    a['spend']+=float(r.get('spend',0) or 0); a['imp']+=int(r.get('impressions',0) or 0)
    for x in r.get('actions',[]) or []:
        if x['action_type']=='add_to_cart': a['atc']+=float(x.get('value',0) or 0)
        if x['action_type']=='initiate_checkout': a['ic']+=float(x.get('value',0) or 0)
        if x['action_type']=='purchase': a['p']+=float(x.get('value',0) or 0)
    for x in r.get('action_values',[]) or []:
        if x['action_type']=='purchase': a['rev']+=float(x.get('value',0) or 0)
print(f"\n=== DAILY: spend on the SOLD-OUT B2G1F page ===")
print(f"  {'date':12s} {'spend':>8s} {'imp':>7s} {'atc':>5s} {'ic':>4s} {'purch':>5s} {'rev':>8s} {'roas':>6s}")
tot=0; dead=0
for k in sorted(agg):
    v=agg[k]; tot+=v['spend']
    flag=''
    if v['atc']>0 and v['p']==0: flag='  <-- carts, zero sales'
    print(f"  {k:12s} ${v['spend']:7,.2f} {v['imp']:7,d} {v['atc']:5.0f} {v['ic']:4.0f} {v['p']:5.0f} ${v['rev']:7,.2f} {(v['rev']/v['spend'] if v['spend'] else 0):5.2f}x{flag}")
print(f"  TOTAL ${tot:,.2f}")
