# -*- coding: utf-8 -*-
"""Every cross-product tile must land on a product that actually matches its label.

"Capri" must open a Capri product, "Medium Warm" a fleece/thermal one, "2X" the plus-size one.
A tile that resolves to a live product is not enough - it has to be the RIGHT live product.
"""
import json
import re

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { handle title status
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""
cur, rows = None, []
while True:
    r = sp.call(Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

by_handle = {p['handle']: p for p in rows}
live = {h for h, p in by_handle.items() if p['status'] == 'ACTIVE'}

# what the target should look like for a given tile label
EXPECT = {
    'capri': ['capri'],
    'pedal pusher': ['pedal'],
    'crop': ['crop'],
    '3 inches': ['biker', '-3'],
    '5 inches': ['biker', '-5'],
    '7 inches': ['biker', '-7'],
    '9 inches': ['biker', '-9'],
    '7/8 length': ['7-8', '78', 'leggings'],
    'full length': ['full', 'leggings'],
    'light warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    'medium warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    'extra warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    'ultra warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    '1x': ['plus'], '2x': ['plus'], '3x': ['plus'], '4x': ['plus'],
}

KEYS = ['pdp_length_links', 'pdp_warmth_links', 'pdp_plus_size_links']
total = ok = dead = mismatch = 0
bad = []
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    for k in KEYS:
        try:
            rs = json.loads(mf.get(k) or 'null') or []
        except Exception:
            continue
        for x in rs:
            if not x.get('exists') or x.get('current'):
                continue
            total += 1
            lab = (x.get('label') or '').strip().lower()
            h = x.get('handle')
            if h not in live:
                dead += 1
                bad.append((p['handle'], k, lab, h, 'NOT LIVE'))
                continue
            target = (by_handle[h]['handle'] + ' ' + by_handle[h]['title']).lower()
            want = EXPECT.get(lab)
            if want and not any(w in target for w in want):
                mismatch += 1
                bad.append((p['handle'], k, lab, h, 'label/target mismatch'))
            else:
                ok += 1

print('cross-product tiles checked : %d' % total)
print('   land on the right product: %d' % ok)
print('   dead (not live)          : %d' % dead)
print('   wrong product for label   : %d' % mismatch)
if bad:
    print('\nproblems:')
    for b in bad[:20]:
        print('   %-44s %-20s %-14s -> %-46s %s'
              % (b[0][:42], b[1], b[2][:12], b[3][:44], b[4]))
