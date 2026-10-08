# -*- coding: utf-8 -*-
"""The $149 tier advertises 'a free Belt Bag' and then charges $12.95 for it.

Both gift products are UNLISTED products that exist only to be added by the bag's gift ladder
(templates/cart.halara.json gift_tiers). The tote is already $0.00; the belt bag was never
zeroed. Set every variant of both gift products to 0.00 so 'free' is true at checkout.
"""
import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

HANDLES = [
    'belt-bag-fanny-pack-crossbody-bags-for-women-everywhere-belt-bag-black',
    '1-200-pack-available-canvas-reusable-tote-bags-with-handles-tote-bag-a3-beige',
]

QP = """
query($q: String!) {
  products(first: 1, query: $q) {
    edges { node { id handle title status
      variants(first: 100) { nodes { id title price compareAtPrice } } } }
  }
}
"""
BULK = """
mutation($pid: ID!, $v: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $pid, variants: $v) {
    productVariants { id price }
    userErrors { field message }
  }
}
"""

for h in HANDLES:
    edges = sp.call(QP, {'q': 'handle:' + h})['products']['edges']
    if not edges:
        print('  not found:', h[:56])
        continue
    n = edges[0]['node']
    paid = [v for v in n['variants']['nodes'] if float(v['price']) > 0]
    print('%-44s %-9s %d variants, %d priced > 0'
          % (n['title'][:42], n['status'], len(n['variants']['nodes']), len(paid)))
    if not paid:
        print('      already free')
        continue
    upd = [{'id': v['id'], 'price': '0.00'} for v in paid]
    for i in range(0, len(upd), 250):
        r = sp.call(BULK, {'pid': n['id'], 'v': upd[i:i + 250]})
        ue = r['productVariantsBulkUpdate']['userErrors']
        if ue:
            print('      ERROR', ue[:2])
            break
    else:
        for v in paid[:6]:
            print('      %-20s $%s -> $0.00' % (v['title'][:18], v['price']))

print()
print('verify:')
for h in HANDLES:
    edges = sp.call(QP, {'q': 'handle:' + h})['products']['edges']
    if not edges:
        continue
    n = edges[0]['node']
    still = [v for v in n['variants']['nodes'] if float(v['price']) > 0]
    print('  %-44s variants still charged: %d' % (n['title'][:42], len(still)))
