# -*- coding: utf-8 -*-
import json, re, urllib.parse
M = json.load(open('_match.json', encoding='utf-8'))
ALL = json.load(open('_all_products.json', encoding='utf-8'))

def toks(s):
    s = urllib.parse.unquote(s).lower().replace('™','')
    s = re.sub(r'^(celeste|halara)-', '', s)
    s = s.replace('halaramagic','').replace('halara','')
    s = re.sub(r'-?\d{1,2}-\d{2,4}$','',s)
    # split camelCase runs into words too
    s = re.sub(r'([a-z])([A-Z])', r'\1-\2', s)
    return [t for t in re.split(r'[^a-z0-9]+', s.lower()) if t and t not in
            {'the','with','and','a','of','flex','fabric'}]

prods = []
for p in ALL:
    prods.append({'handle': p['handle'], 'title': p['title'], 'status': p['status'],
                  'price': p['priceRangeV2']['minVariantPrice']['amount'],
                  'gid': p['id'], 'vcount': p['variantsCount']['count'],
                  'opts': [(o['name'], len(o['optionValues'])) for o in p['options']],
                  'T': set(toks(p['handle']))})

print(f"{'#':<3}{'HALARA TITLE':<64}{'VERDICT':<9}{'JAC':<6}{'STORE HANDLE':<52}{'COLORS'}")
print('-'*160)
res = []
for m in M:
    ht = set(toks(m['halara_slug']))
    scored = []
    for p in prods:
        inter = len(ht & p['T']); union = len(ht | p['T'])
        jac = inter/union if union else 0
        cov = inter/len(ht) if ht else 0
        scored.append((jac, cov, p))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    jac, cov, best = scored[0]
    price_ok = abs(float(best['price']) - float(m['price'])) < 0.01
    if jac >= 0.80: v = 'EXACT'
    elif jac >= 0.60 and cov >= 0.75: v = 'STRONG'
    elif jac >= 0.45: v = 'LIKELY'
    else: v = 'MISSING'
    colors = next((c for n, c in best['opts'] if n.lower() in ('color','colour')), 0)
    print(f"{m['n']:<3}{m['halara_title'][:62]:<64}{v:<9}{jac:<6.2f}{best['handle'][:50]:<52}"
          f"{colors} vs {m['colors']+1} {'' if price_ok else '  PRICE ' + best['price'] + ' vs ' + m['price']}")
    m.update({'verdict2': v, 'jac': round(jac,3), 'cov': round(cov,3),
              'match_handle': best['handle'] if v != 'MISSING' else None,
              'match_gid': best['gid'] if v != 'MISSING' else None,
              'match_title': best['title'] if v != 'MISSING' else None,
              'match_status': best['status'] if v != 'MISSING' else None,
              'match_price': best['price'] if v != 'MISSING' else None,
              'match_colors': colors, 'match_opts': best['opts'],
              'runners': [{'h': p['handle'], 'j': round(j,3)} for j, c, p in scored[1:4]]})
    res.append(m)
json.dump(res, open('_match.json','w',encoding='utf-8'), indent=1, ensure_ascii=False)
from collections import Counter
print('\n', Counter(r['verdict2'] for r in res))
