import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
root = 'C:/Users/keita/OneDrive/Desktop/Gym Shark/shopify_filters/'
s = json.load(open(root + 'work/celeste_leggings_products.json', encoding='utf-8'))
P = json.load(open(root + 'work/proposed_values_v1.json', encoding='utf-8'))
aud = json.load(open(root + 'store_snapshot/store_audit_raw.json', encoding='utf-8'))
det = json.load(open(root + 'store_snapshot/leggings_detail_raw.json', encoding='utf-8'))
audm = {e['node']['handle']: e['node'] for e in aud['data']['leggings']['edges']}
detm = {e['node']['handle']: e['node'] for e in det['data']['products']['edges']}
ph = {x['handle']: x for x in P['products']}
for r in s:
    h = r['handle']; q = ph[h]; a = audm[h]; d = detm[h]
    flags = ' || '.join(q['cleanup_flags']).lower()
    mf = {e['node']['key']: e['node']['value'] for e in a['metafields']['edges']}
    out = []
    inv = a.get('totalInventory')
    if r['status'] == 'ACTIVE' and inv == 0 and 'inventory 0' not in flags and 'totalinventory 0' not in flags: out.append('inv0 not flagged')
    if inv is not None and inv < 0 and 'negative' not in flags: out.append('negative inv %s not flagged' % inv)
    if inv is not None and inv > 1000000 and 'inventory looks wrong' not in flags: out.append('huge inv not flagged')
    ov = mf.get('pdp_title_override', '')
    if ov.lower().startswith('halara') and 'halara' not in flags: out.append('Halara override not flagged')
    if 'halara' in flags and 'override starts with competitor' in flags and not ov.lower().startswith('halara'): out.append('Halara override flag WRONG: ' + ov)
    cdn = [k for k in ('pdp_fabric_features', 'pdp_highlight_cards') if 'halaracdn' in mf.get(k, '')]
    if cdn and 'halaracdn' not in flags: out.append('halaracdn %s not flagged' % cdn)
    if not cdn and 'pdp_fabric_features' in flags and 'halaracdn' in flags: out.append('halaracdn flag maybe wrong')
    if 'celeste_reviews' in mf and 'halaracdn' in mf['celeste_reviews'] and 'review' not in flags: out.append('review photos halaracdn not flagged (%s)' % r['status'])
    if r.get('fit_features') and r['fit_features'].count('Skinny') > 1 and 'repeats' not in flags: out.append('Skinny repeat not flagged')
    if 'repeats' in flags and not (r.get('fit_features') or '').count('Skinny') > 1: out.append('repeat flag wrong')
    for t in r['tags']:
        if re.match(r'^\d+ for \$', t, re.I) or re.match(r'^buy ', t, re.I):
            if 'unprefixed' not in flags: out.append('unprefixed tag not flagged: ' + t)
    if 'socinched' in h and 'socinched' not in flags: out.append('SoCinched not flagged')
    cat = r['category'] or 'None'
    if r['status'] == 'ACTIVE' and not cat.endswith('Activewear Pants > Leggings'):
        if not any(k in flags for k in ['category is', 'no category']): out.append('category not flagged: ' + cat)
    if 'lululemon' in h and 'lululemon' not in flags: out.append('lululemon not flagged')
    if 'halara' in json.dumps(r['collections']).lower() and 'halara' not in flags: out.append('halara collection not flagged')
    cmp = (d.get('compareAtPriceRange') or {}).get('maxVariantCompareAtPrice', {}).get('amount')
    pmax = r['price_max']
    if cmp and float(cmp) > 0 and float(cmp) >= 2 * float(pmax) and 'compare-at' not in flags: out.append('compare-at %s vs %s not flagged' % (cmp, pmax))
    if out:
        print(r['status'], h[:70], '->', out)
