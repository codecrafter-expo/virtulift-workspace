# -*- coding: utf-8 -*-
"""One pass over all 60: handle quality, link integrity, tile coverage, destination correctness."""
import json
import re
from collections import Counter

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle title status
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


def longest_run(h):
    return max((len(x) for x in re.split(r'[-0-9]+', h)), default=0)


print('products: %d   active: %d' % (len(rows), len(live)))
print()
print('--- HANDLE QUALITY')
halara = [p['handle'] for p in rows if 'halara' in p['handle'].lower()]
runs = [(longest_run(p['handle']), p['handle']) for p in rows]
bad_runs = [x for x in runs if x[0] > 24]
print('   contain "halara"            : %d' % len(halara))
print('   unreadable (run > 24 chars) : %d' % len(bad_runs))
print('   longest word-run overall    : %d' % max(r[0] for r in runs))
for n, h in sorted(bad_runs, reverse=True)[:5]:
    print('      run=%-3d %s' % (n, h[:80]))

EXPECT = {
    'capri': ['capri'], 'pedal pusher': ['pedal'], 'crop': ['crop'],
    '3 inches': ['-3'], '5 inches': ['-5'], '7 inches': ['-7'], '9 inches': ['-9'],
    'light warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    'medium warm': ['fleece', 'thermal', 'heat', 'warm', 'plush', 'flare'],
    'extra warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    'ultra warm': ['fleece', 'thermal', 'heat', 'warm', 'plush'],
    '1x': ['plus'], '2x': ['plus'], '3x': ['plus'], '4x': ['plus'],
}
KEYS = ['pdp_length_links', 'pdp_warmth_links', 'pdp_plus_size_links']
tot = shown = hidden = dead = wrong = 0
issues = []
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    for k in KEYS:
        try:
            rs = json.loads(mf.get(k) or 'null') or []
        except Exception:
            continue
        for x in rs:
            if x.get('current'):
                continue
            tot += 1
            h, lab = x.get('handle'), (x.get('label') or '').strip().lower()
            if not x.get('exists'):
                hidden += 1
                issues.append((p['handle'], k, lab, h, 'HIDDEN'))
                continue
            shown += 1
            if h not in live:
                dead += 1
                issues.append((p['handle'], k, lab, h, 'DEAD'))
                continue
            target = (by_handle[h]['handle'] + ' ' + by_handle[h]['title']).lower()
            want = EXPECT.get(lab)
            if want and not any(w in target for w in want):
                wrong += 1
                issues.append((p['handle'], k, lab, h, 'WRONG TARGET'))

print()
print('--- SIBLING TILES')
print('   total       : %d' % tot)
print('   rendered    : %d' % shown)
print('   hidden      : %d' % hidden)
print('   dead        : %d' % dead)
print('   wrong target: %d' % wrong)
if issues:
    print()
    for i in issues[:15]:
        print('   %-44s %-20s %-13s -> %-44s %s'
              % (i[0][:42], i[1], str(i[2])[:11], str(i[3])[:42], i[4]))

print()
print('--- BUY-BOX METAFIELDS present')
need = ['pdp_axis_label', 'pdp_axis_order', 'pdp_available_colors', 'pdp_size_order', 'pdp_us_size_map']
c = Counter()
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    for k in need:
        if (mf.get(k) or '').strip() not in ('', '[]', '{}', 'null'):
            c[k] += 1
for k in need:
    print('   %-24s %d/%d' % (k, c[k], len(rows)))
