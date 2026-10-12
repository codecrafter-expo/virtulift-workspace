import json, re
A=json.load(open('data/assets.json'))
V=json.load(open('data/videos.json'))

def classify(e):
    n=' | '.join(e['names']); nl=n.lower()
    body=' '.join(e['bodies']).lower(); title=' '.join(e['titles']).lower()
    link=' '.join(e['links']).lower()
    kind=e['kind']
    # ---- format ----
    if kind=='I':
        if re.search(r'\bfifty-|b2g1-|clearance|buy 1 get 1|offer -',nl): fmt='Offer / discount static'
        elif 'education' in nl: fmt='Feature-education infographic'
        elif re.search(r'img0[1-5]|three panels|feature callouts|type block|triple crop|two rear',nl): fmt='Feature-callout multi-panel static'
        elif 'carousel' in nl or 'new arrivals' in nl: fmt='Catalog / carousel'
        elif re.search(r'product focus|product img|product features|fanka',nl): fmt='Studio product static'
        elif re.search(r'as1-',nl): fmt='Studio/lifestyle model static'
        elif 'new sales ad' in nl: fmt='Off-product static (bodysuit)'
        elif 'fast moss' in nl or 'brxl' in nl: fmt='Competitor-sourced static'
        else: fmt='Other static'
    else:
        if 'latina testimonial' in nl: fmt='Reply-to-comment UGC testimonial'
        elif re.search(r'trybe=',nl): fmt='Trybe creator testimonial'
        elif re.search(r'^a[1-4] |^a[1-4]—|a1 body|a2 —|a3 —|a4 ',nl): fmt='Scripted pain-point angle'
        elif re.search(r'\bugc - ',nl): fmt='Edited UGC angle (compilation/VO)'
        elif re.search(r'wk[34]-c[ab]',nl): fmt='Sourced TikTok try-on (Kalodata)'
        elif re.search(r'cb-01',nl): fmt='Concept-board video'
        elif re.search(r's7_multi-angle',nl): fmt='Multi-angle compilation (engine)'
        elif re.search(r'c0\d \| v\d|l0\d \| v\d',nl): fmt='B2G1F concept video'
        else: fmt='Other video'
    # ---- funnel intent of the CREATIVE ----
    offer_words=re.search(r'buy 2|buy 3|b2g1|get 1 free|50% off|clearance|last chance|sale ends|% off|for \$|each\b|limited time',nl+' '+body+' '+title)
    proof_words=re.search(r'education|feature|callout|three panels|mechanism|anti-dupe|pain point|comparison|markup|dupe|tummy control|review',nl)
    if fmt in ('Offer / discount static','Catalog / carousel','B2G1F concept video'): stage='BOFU (offer/price)'
    elif fmt in ('Feature-education infographic','Feature-callout multi-panel static','Scripted pain-point angle','Trybe creator testimonial'): stage='MOFU (proof/objection)'
    elif fmt in ('Edited UGC angle (compilation/VO)','Multi-angle compilation (engine)'): stage='TOFU/MOFU (social proof)'
    elif fmt=='Off-product static (bodysuit)': stage='BROKEN (wrong product)'
    elif offer_words and kind=='I': stage='BOFU (offer/price)'
    else: stage='TOFU (desire/discovery)'
    return fmt, stage

for k,e in A.items():
    f,s=classify(e); e['format']=f; e['stage']=s
    vid=e.get('vid')
    if vid and vid in V:
        e['dur']=V[vid].get('dur'); e['res']=V[vid].get('ar'); e['matched']=bool(V[vid].get('local'))
json.dump(A,open('data/assets.json','w'),indent=1)

def agg(rows):
    d=dict(n=len(rows),spend=0,imp=0,clicks=0,lpv=0,atc=0,ic=0,purch=0,rev=0)
    for e in rows:
        for f in ('spend','imp','clicks','lpv','atc','ic','purch','rev'): d[f]+=e[f]
    return d
def line(label,d):
    ctr=100*d['clicks']/d['imp'] if d['imp'] else 0
    cpm=1000*d['spend']/d['imp'] if d['imp'] else 0
    roas=d['rev']/d['spend'] if d['spend'] else 0
    cpa=d['spend']/d['purch'] if d['purch'] else 0
    atclpv=100*d['atc']/d['lpv'] if d['lpv'] else 0
    icatc=100*d['ic']/d['atc'] if d['atc'] else 0
    print(f"  {label:42s} n={d['n']:3d} ${d['spend']:8,.0f} {d['imp']:7,d} {ctr:5.2f}% ${cpm:6.2f} {d['lpv']:5d} {d['atc']:4d} {d['ic']:3d} {d['purch']:3d} ${d['rev']:7,.0f} {roas:5.2f}x {('$%.0f'%cpa) if cpa else '   -':>7}")

rows=list(A.values())
hdr=f"  {'':42s} {'n':>5} {'spend':>9} {'imp':>7} {'ctr':>6} {'cpm':>7} {'lpv':>5} {'atc':>4} {'ic':>3} {'p':>3} {'rev':>8} {'roas':>6} {'cpa':>7}"
print("="*150); print("BY FUNNEL STAGE OF THE CREATIVE (all ads >=100 impressions)"); print("="*150); print(hdr)
byst={}
for e in rows: byst.setdefault(e['stage'],[]).append(e)
for k,v in sorted(byst.items(),key=lambda x:-sum(y['spend'] for y in x[1])): line(k,agg(v))
print()
print("="*150); print("BY CREATIVE FORMAT"); print("="*150); print(hdr)
byf={}
for e in rows: byf.setdefault(e['format'],[]).append(e)
for k,v in sorted(byf.items(),key=lambda x:-sum(y['spend'] for y in x[1])): line(k,agg(v))
