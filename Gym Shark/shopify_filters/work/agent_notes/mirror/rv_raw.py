import json, sys, re, html
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
m=json.load(open('shopify_filters/work/gymshark_mirror_values_v1.json',encoding='utf-8'))['products']
pv={x['handle']:x for x in json.load(open('shopify_filters/work/proposed_values_corrected.json',encoding='utf-8'))['products']}
def strip(v):
    v = re.sub(r'<[^>]+>', ' ', v); v = html.unescape(v)
    return re.sub(r'\s+', ' ', v).strip()
out=open('shopify_filters/work/agent_notes/mirror/rv_raw.txt','w',encoding='utf-8')
skipkeys=('size_chart','swatch','rating','review','image','media','model','video','gallery','color','colour','offer','promo','care','discount','google','seo','optimize','product')
for i,x in enumerate(m):
    h=x['handle']; n=nodes.get(h)
    out.write(f"\n########## {i} {x['title']}  [{h}]\n")
    out.write("MIRROR: "+json.dumps({k:x[k] for k in ['product_type','features','fit','rise','activity','collection']},ensure_ascii=False)+"\n")
    q=pv[h]
    out.write("PV: "+json.dumps({k:q.get(k) for k in ['waist_rise','pants_length_type','activity','activewear_clothing_features','pocket_type','size_type','custom_product_line','custom_legging_style','custom_legging_benefits']},ensure_ascii=False)+"\n")
    out.write("TAGS: "+json.dumps(n.get('tags'),ensure_ascii=False)+"\n")
    for e in n['metafields']['edges']:
        mm=e['node']
        if mm['namespace'] in ('judgeme','air_reviews_product','reviews','spr','foxkit-discount','allProduct','isEmpty','isOptimize','mc-facebook','mm-google-shopping'): continue
        k=mm['namespace']+'.'+mm['key']
        if any(s in mm['key'] for s in skipkeys): continue
        v=mm['value']
        if mm['key'] in ('pdp_fabric_features','pdp_highlight_cards'):
            try:
                arr=json.loads(v)
                sv=' || '.join(' / '.join(str(it.get(kk)) for kk in it if kk not in ('icon','image')) for it in arr)
            except Exception: sv=v[:500]
        else:
            sv=strip(v)
        if len(sv)>1200: sv=sv[:1200]+'...'
        out.write(f"  {k}: {sv}\n")
out.close()
