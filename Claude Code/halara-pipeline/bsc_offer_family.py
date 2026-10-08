# -*- coding: utf-8 -*-
"""Re-sync custom.offer_family from TRUE offer-collection membership.

snippets/cl-offer.liquid is the single source of truth for a product's offer label, and it reads
custom.offer_family. Its own header says why, and says the sync must be re-run whenever a product
joins or leaves an offer collection:

    Liquid's product.collections is capped (measured: median 7, max 23 on this store, with seven
    products carrying their offer collection at index 20+), so a `for c in product.collections`
    membership test silently misses them. offer_family is written from the Admin API, which has no
    such cap.

That sync (set_offer_family.py) lives in another workstream and is not in this repo, so it had
drifted: of 215 products in best-seller-clone only 10 carried a family, and 192 were unset - which
is why almost every tile rendered no offer while Halara shows one on nearly all of them.

This INVENTS NOTHING. A product gets a family only if it is really in the collection the live
automatic discount is scoped to, so every label shown is one Shopify will actually honour:

    b2g1f   buy-2-get-1-free        BXGY, buy 2 get 1 free      -> "Buy 2, Get 1 Free"
    volume  offer-volume-break      Buy 2 -10%, Buy 3 -20%      -> "Buy 2, 10% Off | Buy 3, 20% Off"
    none    in neither              -> no label, anywhere

`pack` (tc-ladder-leggings-core) is deliberately NOT assigned: that collection holds one product
with zero active variants, so its discounts apply to nothing a shopper can buy. cl-offer already
refuses to label it.

  python bsc_offer_family.py plan          # show the diff, write nothing
  python bsc_offer_family.py apply
  python bsc_offer_family.py plan --all    # every product in the shop, not just the collection
"""
from __future__ import annotations

import sys
from collections import Counter

import halara_common as hc
import upload_shopify_draft as U

FAMILY_FOR = [
    ('buy-2-get-1-free', 'b2g1f'),
    ('offer-volume-break', 'volume'),
    # 2026-09-30: price-pack tiers, each scoped to its own live automatic percentage discount.
    # Two collections per label because one percentage cannot reach one price point from two
    # different list prices ($34.95 and $39.95 both land on "2 for $59", at 15.59% and 26.16%).
    ('offer-2for59-3495', 'pack59'),
    ('offer-2for59-3995', 'pack59'),
    ('offer-2for69-3995', 'pack69'),
    ('offer-2for69-4495', 'pack69'),
]
TARGET_COLLECTION = 'best-seller-clone'

COLL_Q = """
query($h: String!, $c: String) {
  collectionByHandle(handle: $h) {
    title
    products(first: 250, after: $c) {
      pageInfo { hasNextPage endCursor }
      edges { node { id handle } }
    }
  }
}
"""
ALL_Q = """
query($c: String) {
  products(first: 250, after: $c) {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle status
      metafield(namespace: "custom", key: "offer_family") { value } } }
  }
}
"""
SET_M = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { userErrors { field message } }
}
"""


def collection_handles(sp, handle):
    cur, out = None, {}
    while True:
        c = sp.call(COLL_Q, {'h': handle, 'c': cur})['collectionByHandle']
        if not c:
            return {}
        for e in c['products']['edges']:
            out[e['node']['handle']] = e['node']['id']
        if not c['products']['pageInfo']['hasNextPage']:
            break
        cur = c['products']['pageInfo']['endCursor']
    return out


def main(argv):
    apply = 'apply' in argv
    everywhere = '--all' in argv
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)

    member = {}
    for handle, fam in FAMILY_FOR:
        m = collection_handles(sp, handle)
        print('%-24s -> %-8s %d products' % (handle, fam, len(m)))
        for h in m:
            if h in member and member[h] != fam:
                print('   CONFLICT %s is in both offer collections; leaving it alone' % h[:50])
                member[h] = None
            else:
                member.setdefault(h, fam)

    scope = None
    if not everywhere:
        scope = set(collection_handles(sp, TARGET_COLLECTION))
        print('\nscope: collection %s (%d products)' % (TARGET_COLLECTION, len(scope)))
    else:
        print('\nscope: every product in the shop')

    cur, rows = None, []
    while True:
        r = sp.call(ALL_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']

    payload, changes = [], Counter()
    for p in rows:
        if scope is not None and p['handle'] not in scope:
            continue
        want = member.get(p['handle'], 'none')
        if want is None:            # conflicted, do not guess
            continue
        have = ((p.get('metafield') or {}).get('value') or '').strip()
        if have == want:
            changes['already correct'] += 1
            continue
        changes['%s -> %s' % (have or '(unset)', want)] += 1
        payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': 'offer_family',
                        'type': 'single_line_text_field', 'value': want})

    print('\nchanges:')
    for k, v in changes.most_common():
        print('   %-26s %d' % (k, v))
    print('\nmetafield writes needed: %d' % len(payload))
    if not apply:
        print('(plan only - pass "apply" to write)')
        return

    wrote = 0
    for i in range(0, len(payload), 25):
        batch = payload[i:i + 25]
        r = sp.call(SET_M, {'m': batch})
        errs = r['metafieldsSet']['userErrors']
        for e in errs:
            print('   ERR', e)
        wrote += 0 if errs else len(batch)
    print('wrote offer_family on %d of %d attempted' % (wrote, len(payload)))


if __name__ == '__main__':
    main(sys.argv[1:])
