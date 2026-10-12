import json
d=json.load(open('data/meta_lifetime_pull.json'))
# ads in the Retargeting campaign
rc=[c for c in d['campaigns'] if 'retarget' in c['name'].lower()]
print("=== Retargeting campaign ===")
for c in rc:
    print(f"  {c['name']} | status={c.get('status')} eff={c.get('effective_status')} created={c.get('created_time','')[:10]} obj={c.get('objective')} daily_budget={c.get('daily_budget')}")
    rads=[a for a in d['ads'] if a.get('campaign_id')==c['id']]
    print(f"  ads inside: {len(rads)}")
    for a in rads[:10]:
        print(f"    - {a['name'][:60]} status={a.get('effective_status')}")

at=d['account_totals']['data'][0]
def A(k,f='actions'):
    for x in at.get(f,[]) or []:
        if x['action_type']==k: return float(x['value'])
    return 0.0
imp=float(at['impressions']); spend=float(at['spend'])
lc=A('link_click'); lpv=A('landing_page_view'); vc=A('view_content')
atc=A('add_to_cart'); ic=A('initiate_checkout'); api=A('add_payment_info'); p=A('purchase'); lead=A('lead')
rev=A('purchase','action_values')

print("\n" + "="*78)
print("CELESTE LIFETIME META FUNNEL  (2025-12-13 -> 2026-10-12, 7d-click/1d-view)")
print("="*78)
bench={'imp_lc':None,'lc_lpv':(80,90),'lpv_atc':(8,12),'atc_ic':(50,65),'ic_p':(55,75),'atc_p':(30,45),'lpv_p':(2.5,4.0)}
def line(name,num,den,b=None):
    r=100*num/den if den else 0
    s=f"  {name:34s} {num:9,.0f} / {den:9,.0f} = {r:6.2f}%"
    if b: s+=f"   benchmark {b[0]}-{b[1]}%  ->  {'OK' if r>=b[0] else 'LEAK' if r<b[0]*0.75 else 'soft'}"
    print(s)
print(f"  {'Spend':34s} ${spend:,.2f}")
print(f"  {'Impressions':34s} {imp:,.0f}   CPM ${1000*spend/imp:.2f}")
print(f"  {'Reach':34s} {float(at['reach']):,.0f}   freq {imp/float(at['reach']):.2f}")
line("Link clicks / impressions",lc,imp)
line("Landing page view / link click",lpv,lc,bench['lc_lpv'])
line("View content / LPV",vc,lpv)
line("Add to cart / LPV",atc,lpv,bench['lpv_atc'])
line("Initiate checkout / ATC",ic,atc,bench['atc_ic'])
line("Add payment info / IC",api,ic)
line("Purchase / IC",p,ic,bench['ic_p'])
line("Purchase / ATC",p,atc,bench['atc_p'])
line("Purchase / LPV",p,lpv,bench['lpv_p'])
print(f"\n  {'Email/SMS leads captured':34s} {lead:,.0f}   ({100*lead/lpv:.2f}% of LPV)")
print(f"  {'Revenue (Meta-attributed)':34s} ${rev:,.2f}")
print(f"  {'ROAS':34s} {rev/spend:.3f}x")
print(f"  {'AOV':34s} ${rev/p:.2f}" if p else "")
print(f"  {'CPA (cost per purchase)':34s} ${spend/p:.2f}" if p else "")
print(f"  {'Cost per ATC':34s} ${spend/atc:.2f}")
print(f"  {'Cost per LPV':34s} ${spend/lpv:.2f}")
print(f"  {'Cost per lead':34s} ${spend/lead:.2f}" if lead else "")
print(f"\n  ATC value reported:      ${A('add_to_cart','action_values'):,.2f}")
print(f"  IC value reported:       ${A('initiate_checkout','action_values'):,.2f}")
print(f"  Purchase value:          ${rev:,.2f}")
print(f"  >>> Value that reached a cart but never purchased: ${A('add_to_cart','action_values')-rev:,.2f}")

print("\n=== MONTHLY TREND ===")
print(f"  {'month':10s} {'spend':>9s} {'imp':>8s} {'ctr':>6s} {'cpm':>7s} {'lpv':>6s} {'atc':>5s} {'ic':>4s} {'purch':>5s} {'rev':>9s} {'roas':>6s}")
for m in d['monthly']:
    def M(k,f='actions'):
        for x in m.get(f,[]) or []:
            if x['action_type']==k: return float(x['value'])
        return 0.0
    sp=float(m.get('spend',0)); r=M('purchase','action_values')
    print(f"  {m['date_start'][:7]:10s} ${sp:8,.0f} {int(m.get('impressions',0)):8,d} {float(m.get('ctr',0) or 0):5.2f}% ${float(m.get('cpm',0) or 0):6.2f} {M('landing_page_view'):6.0f} {M('add_to_cart'):5.0f} {M('initiate_checkout'):4.0f} {M('purchase'):5.0f} ${r:8,.0f} {(r/sp if sp else 0):5.2f}x")
