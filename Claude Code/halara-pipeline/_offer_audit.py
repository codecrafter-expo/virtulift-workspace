# -*- coding: utf-8 -*-
"""Distinct Halara offers across the 60, and the store collections available to hold them."""
import json
from collections import Counter, defaultdict

import halara_common as hc
import upload_shopify_draft as U
from bsc_build import handle_for

SRC = json.load(open('_bsc_halara.json', encoding='utf-8'))

by_label = defaultdict(list)
for slug, rec in SRC.items():
    a = rec.get('activity') or {}
    by_label[(a.get('label') or '(none)', a.get('handle') or '')].append(slug)

print('DISTINCT HALARA OFFERS across the 60')
print('%-34s %-26s %s' % ('LABEL', 'HALARA COLLECTION', 'N'))
print('-' * 74)
for (lab, h), slugs in sorted(by_label.items(), key=lambda x: -len(x[1])):
    print('%-34s %-26s %d' % (lab[:32], h[:24], len(slugs)))

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
Q = """
query($c: String) {
  collections(first: 100, after: $c) {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle title productsCount { count } ruleSet { rules { column relation condition } } } } }
}
"""
cur, cols = None, []
while True:
    r = sp.call(Q, {'c': cur})['collections']
    cols += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

print()
print('STORE OFFER COLLECTIONS (candidates)')
for c in cols:
    h = c['handle']
    if any(k in h for k in ('buy-', 'offer', 'for-', 'get-')):
        kind = 'SMART' if c['ruleSet'] else 'manual'
        print('   %-28s %-34s %4d  %s' % (h[:26], c['title'][:32], c['productsCount']['count'], kind))

print()
print('ACTIVE automatic discounts and what they are scoped to:')
QD = """
{ automaticDiscountNodes(first: 40) { edges { node { automaticDiscount {
  __typename
  ... on DiscountAutomaticBasic { title status customerGets { items {
      ... on DiscountCollections { collections(first: 3) { nodes { handle } } }
      ... on AllDiscountItems { allItems } } } }
  ... on DiscountAutomaticBxgy { title status customerGets { items {
      ... on DiscountCollections { collections(first: 3) { nodes { handle } } }
      ... on AllDiscountItems { allItems } } } }
} } } }
"""
for e in sp.call(QD)['automaticDiscountNodes']['edges']:
    d = e['node']['automaticDiscount']
    if d.get('status') != 'ACTIVE':
        continue
    items = (d.get('customerGets') or {}).get('items') or {}
    scope = 'ALL' if items.get('allItems') else [c['handle'] for c in (items.get('collections') or {}).get('nodes', [])]
    print('   %-32s %s' % (str(d.get('title'))[:30], scope))
