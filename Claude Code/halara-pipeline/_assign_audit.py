# -*- coding: utf-8 -*-
"""Where are the 60 assigned right now, and what does the clone collection look like?"""
import json
from collections import Counter

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle status templateSuffix
      collections(first: 30) { nodes { handle } }
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } }
  }
}
"""
cur, rows = None, []
while True:
    r = sp.call(Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

print('hl-* products:', len(rows))
print('statuses      :', dict(Counter(p['status'] for p in rows)))
print('templateSuffix:', dict(Counter(p['templateSuffix'] for p in rows)))

col = Counter()
for p in rows:
    for c in p['collections']['nodes']:
        col[c['handle']] += 1
print()
print('current collection membership:')
for h, n in col.most_common():
    print('   %-34s %d' % (h, n))

OFFER_COLS = {'buy-2-get-1-free', 'buy-2-for-59', 'buy-2-for-69', 'buy-3-for-59',
              'buy-3-for-99', 'buy-1-get-1-free', 'buy-2-get-32-off',
              'buy-2-10-off-buy-3-20-off', 'offer-volume-break'}
in_offer = [p for p in rows if any(c['handle'] in OFFER_COLS for c in p['collections']['nodes'])]
print()
print('products in ANY offer collection: %d/%d' % (len(in_offer), len(rows)))

print()
print('offer metafields currently set:')
mfc = Counter()
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    for k in ('promo_text_short', 'offer_type', 'offer_primary_label', 'pdp_promo_text',
              'offer_quantity_primary', 'offer_collection', 'pdp_promo_collection'):
        if mf.get(k):
            mfc[k] += 1
for k, n in mfc.most_common():
    print('   %-26s %d/%d' % (k, n, len(rows)))

# the clone collection itself
C = """
query($id: ID!, $a: String) {
  collection(id: $id) {
    handle title templateSuffix sortOrder publishedOnCurrentPublication
    productsCount { count }
    products(first: 250, after: $a) { pageInfo { hasNextPage endCursor } nodes { handle status } }
  }
}
"""
cid = sp.call('{collections(first:1,query:"handle:best-seller-clone"){edges{node{id}}}}'
              )['collections']['edges'][0]['node']['id']
prods, after = [], None
while True:
    r = sp.call(C, {'id': cid, 'a': after})['collection']
    meta = r
    prods += r['products']['nodes']
    if not r['products']['pageInfo']['hasNextPage']:
        break
    after = r['products']['pageInfo']['endCursor']
print()
print('BEST SELLER CLONE COLLECTION')
print('   handle    :', meta['handle'])
print('   title     :', meta['title'])
print('   template  :', meta['templateSuffix'])
print('   sortOrder :', meta['sortOrder'])
print('   published :', meta['publishedOnCurrentPublication'])
print('   products  :', meta['productsCount']['count'],
      '| active:', sum(1 for p in prods if p['status'] == 'ACTIVE'),
      '| hl-*:', sum(1 for p in prods if p['handle'].startswith('hl-')))
