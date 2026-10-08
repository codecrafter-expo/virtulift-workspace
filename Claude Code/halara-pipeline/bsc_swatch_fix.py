# -*- coding: utf-8 -*-
"""Write custom.pdp_available_colors so the swatch grid stops inventing sold-out colours.

The PDP proves a colour is buyable by scanning product.variants for one that matches and is
available. Liquid truncates that list at 250, so on the 7 products above that size every colour
whose variants sit past the cut renders struck-through. Measured: 59 swatches shown sold out,
0 of them genuinely unavailable.

A precomputed list of colours that have at least one available variant is exact, tiny, and turns
the template's O(variants) scan into a membership test.
"""
import json

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

LIST_Q = """
query($c: String) {
  products(first: 40, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle variantsCount { count }
      options { name optionValues { name } } } }
  }
}
"""
VAR_Q = """
query($id: ID!, $a: String) {
  product(id: $id) {
    variants(first: 250, after: $a) {
      pageInfo { hasNextPage endCursor }
      nodes { availableForSale selectedOptions { name value } }
    }
  }
}
"""
MSET = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } }
}
"""

cur, prods = None, []
while True:
    r = sp.call(LIST_Q, {'c': cur})['products']
    prods += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

wrote = 0
for p in prods:
    copt = next((o for o in p['options'] if o['name'].lower().startswith('col')), None)
    if not copt:
        continue
    vs, after = [], None
    while True:
        r = sp.call(VAR_Q, {'id': p['id'], 'a': after})['product']['variants']
        vs += r['nodes']
        if not r['pageInfo']['hasNextPage']:
            break
        after = r['pageInfo']['endCursor']

    avail = []
    seen = set()
    for v in vs:
        if not v['availableForSale']:
            continue
        c = next((o['value'] for o in v['selectedOptions'] if o['name'] == copt['name']), None)
        if c and c not in seen:
            seen.add(c)
            avail.append(c)

    res = sp.call(MSET, {'m': [{
        'ownerId': p['id'], 'namespace': 'custom', 'key': 'pdp_available_colors',
        'type': 'json', 'value': json.dumps(avail, ensure_ascii=False)}]})
    ue = res['metafieldsSet']['userErrors']
    if ue:
        print('  ERR', p['handle'][:44], ue[:1])
        continue
    wrote += 1
    total = len(copt['optionValues'])
    if len(avail) != total:
        print('  %-50s %d/%d colours available' % (p['handle'][:48], len(avail), total))

print('pdp_available_colors written on %d/%d products' % (wrote, len(prods)))
