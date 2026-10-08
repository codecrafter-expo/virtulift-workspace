# -*- coding: utf-8 -*-
"""Reproduce the PDP's swatch sold-out test for all 60 products, from data.

The template does, per colour value:
    for _av in selected_product.variants
      if _av.options[color_index] == value and _av.available -> available
Liquid caps product.variants at 250, so on a product with more than that, any colour whose
variants all sit past the cut can never be proven available and renders struck-through.
"""
import json
from collections import Counter

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

LIST_Q = """
query($c: String) {
  products(first: 40, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle variantsCount { count }
      options { name position optionValues { name } } } }
  }
}
"""
VAR_Q = """
query($id: ID!, $a: String) {
  product(id: $id) {
    variants(first: 250, after: $a) {
      pageInfo { hasNextPage endCursor }
      nodes { availableForSale inventoryPolicy inventoryItem { tracked }
              selectedOptions { name value } }
    }
  }
}
"""

cur, prods = None, []
while True:
    r = sp.call(LIST_Q, {'c': cur})['products']
    prods += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

print('checking %d products\n' % len(prods))
print('%-52s %6s %6s %8s %s' % ('HANDLE', 'VARS', 'COLORS', 'SOLDOUT', 'CAUSE'))
print('-' * 104)

bad, rows = [], []
for p in prods:
    copt = next((o for o in p['options'] if o['name'].lower().startswith('col')), None)
    if not copt:
        continue
    colors = [v['name'] for v in copt['optionValues']]
    vs, after = [], None
    while True:
        r = sp.call(VAR_Q, {'id': p['id'], 'a': after})['product']['variants']
        vs += r['nodes']
        if not r['pageInfo']['hasNextPage']:
            break
        after = r['pageInfo']['endCursor']

    first250 = vs[:250]                      # what Liquid actually sees
    seen_all, seen_liquid = set(), set()
    for v in vs:
        c = next((o['value'] for o in v['selectedOptions'] if o['name'] == copt['name']), None)
        if c and v['availableForSale']:
            seen_all.add(c)
    for v in first250:
        c = next((o['value'] for o in v['selectedOptions'] if o['name'] == copt['name']), None)
        if c and v['availableForSale']:
            seen_liquid.add(c)

    struck = [c for c in colors if c not in seen_liquid]
    truly = [c for c in colors if c not in seen_all]
    cause = ''
    if struck:
        cause = 'TRUNCATION (>250 variants)' if len(vs) > 250 and not truly else \
                ('genuinely unavailable' if truly else 'other')
    rows.append({'handle': p['handle'], 'vars': len(vs), 'colors': len(colors),
                 'struck': len(struck), 'truly': len(truly), 'cause': cause,
                 'examples': struck[:4]})
    if struck:
        bad.append(rows[-1])
    print('%-52s %6d %6d %8d %s' % (p['handle'][:50], len(vs), len(colors), len(struck), cause))

print()
print('products with at least one struck-through colour: %d/%d' % (len(bad), len(rows)))
print('total colour swatches shown sold out           : %d' % sum(b['struck'] for b in bad))
print('of those, genuinely unavailable                : %d' % sum(b['truly'] for b in bad))
print('caused purely by the 250-variant Liquid cap    : %d'
      % sum(b['struck'] - b['truly'] for b in bad))
json.dump(rows, open('_swatch_report.json', 'w'), indent=1)
