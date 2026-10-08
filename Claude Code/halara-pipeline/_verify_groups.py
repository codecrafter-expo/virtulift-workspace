# -*- coding: utf-8 -*-
"""Check every hl-* PDP renders the Halara buy-box groups, and that every link tile resolves."""
import json
import re
import sys

import requests

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
HDR = {'User-Agent': 'Mozilla/5.0'}
PREVIEW = '?preview_theme_id=146001920051'

LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { handle status
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""
cur, rows = None, []
while True:
    r = sp.call(LIST_Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

live = {p['handle'] for p in rows if p['status'] == 'ACTIVE'}
print('products: %d  (active: %d)\n' % (len(rows), len(live)))

bad_links, missing_warmth, missing_len, ok = [], [], [], 0
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}

    def js(k):
        try:
            return json.loads(mf.get(k) or 'null')
        except Exception:
            return None

    warm = js('pdp_warmth_links') or []
    lenl = js('pdp_length_links') or []
    plus = js('pdp_plus_size_links') or []

    # every link tile must point at a product that exists AND is active
    for fam, rowsx in (('warmth', warm), ('length', lenl), ('plus', plus)):
        for x in rowsx:
            if not x.get('exists'):
                continue
            h = x.get('handle')
            if h not in live:
                bad_links.append((p['handle'], fam, x.get('label'), h))

    html = requests.get('https://celestelamour.com/products/%s%s' % (p['handle'], PREVIEW),
                        headers=HDR, timeout=60).text
    has_warm_group = 'pdp-warmth-option-block' in html
    has_len_group = 'pdp-length-option-block' in html
    if warm and not has_warm_group:
        missing_warmth.append(p['handle'])
    if not has_len_group:
        missing_len.append(p['handle'])
    if (not warm or has_warm_group) and has_len_group:
        ok += 1

print('PDPs with the Length group          : %d/%d' % (len(rows) - len(missing_len), len(rows)))
print('PDPs needing Warmth that render it  : %d' % (len([p for p in rows if p]) - len(missing_warmth)))
print('fully correct                       : %d/%d' % (ok, len(rows)))
print()
if missing_len:
    print('MISSING Length group:')
    for h in missing_len[:10]:
        print('   ', h[:70])
if missing_warmth:
    print('MISSING Warmth group (but has warmth links):')
    for h in missing_warmth[:10]:
        print('   ', h[:70])
print()
print('link tiles pointing at a non-live product: %d' % len(bad_links))
for b in bad_links[:12]:
    print('   %-46s %-7s %-14s -> %s' % (b[0][:44], b[1], str(b[2])[:12], b[3][:44]))
