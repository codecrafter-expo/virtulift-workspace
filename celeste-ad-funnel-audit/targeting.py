import json
d=json.load(open('data/meta_lifetime_pull.json'))
asets=d['adsets']; camps={c['id']:c for c in d['campaigns']}
spend={}
for r in d['insights_lifetime']:
    spend[r.get('adset_id')]=spend.get(r.get('adset_id'),0)+float(r.get('spend',0) or 0)

print("=== CAMPAIGN OBJECTIVES ===")
co={}
for c in d['campaigns']:
    co.setdefault(c.get('objective','?'),[]).append(c['name'][:40])
for k,v in co.items(): print(f"  {k}: {len(v)}  e.g. {v[:3]}")

print("\n=== RETARGETING AUDIT (per ad set with spend) ===")
ret=warm=cold=0; ret_spend=warm_spend=cold_spend=0.0
cust_aud_used=set(); excl_used=set()
rows=[]
for s in asets:
    sp=round(spend.get(s['id'],0),2)
    t=s.get('targeting',{}) or {}
    ca=t.get('custom_audiences',[]) or []
    ex=t.get('excluded_custom_audiences',[]) or []
    flex=json.dumps(t.get('flexible_spec',[]) or t.get('interests',[]) or [])[:70]
    for a in ca: cust_aud_used.add(a.get('name',a.get('id','?')))
    for a in ex: excl_used.add(a.get('name',a.get('id','?')))
    kind='COLD'
    if ca: kind='RETARGET/LAL'
    if sp>0:
        if kind=='COLD': cold+=1; cold_spend+=sp
        else: ret+=1; ret_spend+=sp
    rows.append((sp,kind,s['name'][:52],camps.get(s.get('campaign_id'),{}).get('objective','')[:22],
                 s.get('optimization_goal','')[:22],[a.get('name','?') for a in ca],[a.get('name','?') for a in ex],flex))
rows.sort(key=lambda x:-x[0])
for sp,kind,nm,obj,og,ca,ex,flex in rows[:30]:
    if sp<=0: continue
    print(f"  ${sp:8,.0f} {kind:12s} {nm:52s} obj={obj:22s} opt={og:22s}")
    if ca: print(f"            custom_aud: {ca}")
    if ex: print(f"            EXCLUDED:   {ex}")
print(f"\n  ad sets with spend using a custom audience (retarget/LAL): {ret}  (${ret_spend:,.2f})")
print(f"  ad sets with spend that are pure COLD interest/broad:       {cold}  (${cold_spend:,.2f})")
print(f"\n  All custom audiences ever TARGETED: {sorted(cust_aud_used) if cust_aud_used else 'NONE'}")
print(f"  All custom audiences ever EXCLUDED: {sorted(excl_used) if excl_used else 'NONE'}")

print("\n=== OPTIMIZATION GOALS by spend ===")
og={}
for s in asets:
    sp=spend.get(s['id'],0)
    g=s.get('optimization_goal','?')
    og[g]=og.get(g,0)+sp
for k,v in sorted(og.items(),key=lambda x:-x[1]):
    if v>0: print(f"  {k:30s} ${v:9,.2f}")

print("\n=== PROMOTED OBJECT (pixel event optimized for) ===")
po={}
for s in asets:
    sp=spend.get(s['id'],0)
    p=(s.get('promoted_object') or {}).get('custom_event_type','(none)')
    po[p]=po.get(p,0)+sp
for k,v in sorted(po.items(),key=lambda x:-x[1]):
    if v>0: print(f"  {k:30s} ${v:9,.2f}")

print("\n=== ATTRIBUTION ===")
at={}
for s in asets:
    sp=spend.get(s['id'],0)
    a=json.dumps(s.get('attribution_spec','(default)'))
    at[a]=at.get(a,0)+sp
for k,v in sorted(at.items(),key=lambda x:-x[1]):
    if v>0: print(f"  {k[:80]:80s} ${v:9,.2f}")
