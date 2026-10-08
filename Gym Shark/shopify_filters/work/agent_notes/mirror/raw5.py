import json, sys, re, html
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))['products']
def strip(v):
    v = re.sub(r'<[^>]+>', ' ', v); v = html.unescape(v)
    return re.sub(r'\s+', ' ', v).strip()
KW = ['squat','sweat','wick','quick','dry','breath','mesh','lightweight','light','weightless','reflect','drawstring','adjust','buckle','seamless','scrunch','ruch','pocket','run','jog','hiit','gym','lift','weight','train','workout','yoga','pilates','barre','dance','hik','tall','petite','short','inseam','rise','high-waist','high waist','flare','bootcut','cross']
out = {}
i=0
for p in pv:
    if not p.get('include_in_leggings_filters'): continue
    i+=1
    n = nodes[p['handle']]
    mf = {m['node']['namespace']+'.'+m['node']['key']: m['node']['value'] for m in n['metafields']['edges']}
    rec = {}
    for k in ['custom.pdp_designed_for_items','custom.pdp_fabric_description','custom.pdp_title_override','custom.pdp_brand_name','custom.pdp_fabric_title','descriptors.short_description','custom.collection_promo_text','custom.pdp_community_points']:
        if k in mf: rec[k] = strip(mf[k])
    if 'custom.pdp_fabric_features' in mf:
        try: rec['fabric_features'] = [x.get('text') for x in json.loads(mf['custom.pdp_fabric_features'])]
        except Exception as e: rec['fabric_features'] = strip(mf['custom.pdp_fabric_features'])[:300]
    if 'custom.pdp_highlight_cards' in mf:
        try: rec['highlights'] = [ (x.get('title'), strip(x.get('description') or '')) for x in json.loads(mf['custom.pdp_highlight_cards'])]
        except Exception as e: rec['highlights'] = strip(mf['custom.pdp_highlight_cards'])[:500]
    other = {k:v for k,v in mf.items() if k.startswith('custom.pdp') and k not in rec and 'size_chart' not in k and 'swatch' not in k and 'rating' not in k and 'review' not in k and 'promo' not in k and 'image' not in k and 'media' not in k}
    rec['other_pdp_keys'] = {k: strip(v)[:300] for k,v in other.items()}
    rec['desc'] = strip(n.get('descriptionHtml') or n.get('description') or '')
    full = json.dumps(rec, ensure_ascii=False).lower()
    rec['kw_hits'] = sorted({k for k in KW if k in full})
    print(f"\n######## {i}. {p['title']}")
    print(json.dumps(rec, ensure_ascii=False, indent=1))
