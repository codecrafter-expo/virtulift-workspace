import json
d=json.load(open('data/meta_lifetime_pull.json'))
camps={c['id']:c for c in d['campaigns']}
spend={}
for r in d['insights_lifetime']:
    spend[r.get('adset_id')]=spend.get(r.get('adset_id'),0)+float(r.get('spend',0) or 0)
print("=== Ad sets that reference ANY custom audience ===")
for s in d['adsets']:
    t=s.get('targeting',{}) or {}
    ca=t.get('custom_audiences',[]) or []; ex=t.get('excluded_custom_audiences',[]) or []
    if ca or ex:
        print(f"  {s['name'][:55]:55s} status={s.get('effective_status',''):22s} spend=${spend.get(s['id'],0):8,.2f}")
        print(f"      campaign={camps.get(s.get('campaign_id'),{}).get('name','')[:55]}")
        print(f"      created={s.get('created_time','')[:10]} targeted={[a.get('name') for a in ca]} excluded={[a.get('name') for a in ex]}")
print("\n=== Ads by effective_status (count, spend) ===")
st={}
ads={a['id']:a for a in d['ads']}
for r in d['insights_lifetime']:
    a=ads.get(r['ad_id'],{}); s=a.get('effective_status','?')
    e=st.setdefault(s,[0,0.0]); e[0]+=1; e[1]+=float(r.get('spend',0) or 0)
for k,v in sorted(st.items(),key=lambda x:-x[1][1]): print(f"  {k:28s} n={v[0]:4d} ${v[1]:9,.2f}")
print("\n=== currently ACTIVE ads with spend ===")
n=0
for r in sorted(d['insights_lifetime'],key=lambda x:-float(x.get('spend',0) or 0)):
    a=ads.get(r['ad_id'],{})
    if a.get('effective_status')=='ACTIVE':
        n+=1
        if n<=25: print(f"  ${float(r.get('spend',0)):7,.0f} imp={int(r.get('impressions',0)):6,d} {r.get('ad_name','')[:52]:52s} | {r.get('campaign_name','')[:30]}")
print(f"  ...total active ads with an insight row: {n}")
