# -*- coding: utf-8 -*-
"""Populate the offer-copy metafields the bag has always read but nobody ever wrote.

THE DEFECT. One unit of a "Buy 2 For $59, 4 For $118" product sat in the bag under "Items (1)" -
the bucket meant for products with no offer at all - instead of under its offer, with a line
telling the shopper what one more item would get them.

THE CAUSE, and it is not the bag's logic. sections/hl-bag.liquid decision point 1 already has the
right tier for this: a line with NO allocation but a live metafield promise joins that offer's
group (tier 2, "METAFIELD PROMISE"). It resolves that promise through snippets/hl-offer-copy.liquid,
which is gated on the product carrying custom.offer_key + custom.offer_collection and on that
collection carrying custom.offer_live. Measured 2026-09-30: offer_key is unset on every product in
the shop and every one of those collection fields is unset too. Migration step M3 in the governance
doc was never run, so hl-offer-copy returned blank for every product, tier 2 could never fire, and
every unallocated offer line fell through to the ungrouped bucket. This script is M3 for the four
price-pack offers.

WHY THE GROUP IS KEYED PER COLLECTION AND NOT PER FAMILY. "Buy 2 For $59, 4 For $118" is served by
TWO discounts, because one fixed per-unit amount cannot reach $59 from both a $34.95 and a $39.95
list price. Each carries its own minimum-2 scoped to its OWN collection, so one item from each tier
earns NOTHING. offer_cart_header is therefore set to that collection's exact admin discount title -
which is also what Shopify puts in discount_application.title - so:
  * a qty-1 line (tier 2, key = offer_cart_header) and a qty-2 line (tier 1, key = the allocation
    title) land in the SAME group, and the group merges as the shopper adds; and
  * the two price tiers stay in SEPARATE groups, so the bag can never count two items towards a
    discount that cannot fire on them.
The qualifier in that title is a key, not copy: hl-bag round 23 heads the group with the ladder's
rung name instead, so no shopper reads "($34.95 styles)".

WHERE EACH FIELD LIVES, and why it is split. The per-tier collections are published to NO channel -
they exist only to scope a discount - so Liquid cannot resolve them at all: a collection_reference
pointing at one comes back blank, which is exactly why the first run of this script changed nothing
on the storefront. Publishing them would put "Offer - 2 for $59 ($34.95 tier)" on the internet as a
browsable page. So:
    offer_collection    -> the PUBLISHED offer page (buy-2-for-59 / buy-2-for-69), which carries
                           every word of shared copy: the ladder, the labels, the nudges, the link
    offer_cart_header   -> on the PRODUCT, the tier's exact admin discount title, because that and
                           only that has to differ per tier so the two pools key apart
offer_discount_titles lists BOTH tier titles, which is correct: it is the set of titles this offer
is allowed to have produced, and a shopper's cart can only ever contain one of them per group.

THE LADDER is Halara's, measured on their own bag on 2026-09-30 by stepping one product 1 -> 4:
    qty 1   "Buy 2 For $59"    Add Now     "Please add more than 2 items!"
    qty 2   "Buy 4 For $118"   Save More   "Add 2 more items for $118!"
    qty 3   "Buy 4 For $118"   Save More   "Add 1 more items for $118!"
    qty 4   "Buy 6 For $177"   Save More   "Add 2 more items for $177!"
The heading names the next rung the shopper can still reach; the nudge counts down to that rung.

THE RUNG PRICES ARE NOT INVENTED. Each pack discount is a fixed amount per item that lands every
unit on one price - $29.50 for the $59 packs, $34.50 for the $69 packs - so N units cost N times
that, and the rungs are exactly Halara's published ones: 2/$59, 4/$118, 6/$177. _cart_ladder_probe.py
measures this against the live cart rather than trusting the arithmetic.

  python bsc_offer_copy.py plan
  python bsc_offer_copy.py apply
"""
from __future__ import annotations

import json
import sys

import halara_common as hc
import upload_shopify_draft as U

# Each pack discount lands every unit on ONE price once its minimum of 2 is met.
UNIT = {'pack59': 29.50, 'pack69': 34.50}
RUNGS = 5                      # 2,4,6,8,10 - deep enough that a real bag never runs off the end
# The PUBLISHED offer page for each family: it carries the shared copy and is where the bag's
# "Add Now" / "Save More" link sends the shopper.
OFFER_PAGE = {'pack59': 'buy-2-for-59', 'pack69': 'buy-2-for-69'}

# The four live automatic discounts, and the title each one puts in discount_application.title.
# Verified against the Admin API on 2026-09-30; the group key depends on these matching exactly.
TIERS = {
    'offer-2for59-3495': ('pack59', 'Buy 2 For $59, 4 For $118 ($34.95 styles)'),
    'offer-2for59-3995': ('pack59', 'Buy 2 For $59, 4 For $118 ($39.95 styles)'),
    'offer-2for69-3995': ('pack69', 'Buy 2 For $69, 4 For $138 ($39.95 styles)'),
    'offer-2for69-4495': ('pack69', 'Buy 2 For $69, 4 For $138 ($44.95 styles)'),
}
LABEL = {'pack59': 'Buy 2 For $59, 4 For $118',
         'pack69': 'Buy 2 For $69, 4 For $138'}

COLL_Q = """
query($h: String!, $c: String) {
  collectionByHandle(handle: $h) {
    id handle title
    products(first: 250, after: $c) {
      pageInfo { hasNextPage endCursor }
      edges { node { id handle } }
    }
  }
}
"""
SET_M = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { userErrors { field message } }
}
"""


def money(x):
    """$59 not $59.00 - Halara writes whole dollars whole, and these rungs always are."""
    return ('$%.2f' % x).replace('.00', '')


def ladder(family):
    unit = UNIT[family]
    return '|'.join('%d:%s' % (2 * i, money(2 * i * unit)) for i in range(1, RUNGS + 1))


def collection(sp, handle):
    cur, prods, node = None, {}, None
    while True:
        c = sp.call(COLL_Q, {'h': handle, 'c': cur})['collectionByHandle']
        if not c:
            return None, {}
        node = c
        for e in c['products']['edges']:
            prods[e['node']['handle']] = e['node']['id']
        if not c['products']['pageInfo']['hasNextPage']:
            break
        cur = c['products']['pageInfo']['endCursor']
    return node, prods


def main(argv):
    apply = 'apply' in argv
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)

    # Resolve the published offer page for each family: it carries the shared copy and the link.
    page = {}
    for fam, handle in OFFER_PAGE.items():
        node, _ = collection(sp, handle)
        if not node:
            print('MISSING offer page %s' % handle)
            return 1
        page[fam] = node
        print('%-8s copy + link -> /collections/%s' % (fam, node['handle']))

    payload, product_rows = [], []
    for fam, node in page.items():
        titles = sorted(t for _, (f, t) in TIERS.items() if f == fam)
        fields = {
            'offer_live':             ('boolean', 'true'),
            'offer_cart_header':      ('single_line_text_field', LABEL[fam]),
            'offer_discount_titles':  ('list.single_line_text_field', json.dumps(titles)),
            'offer_min_qty':          ('number_integer', '2'),
            'offer_cart_ladder':      ('single_line_text_field', ladder(fam)),
            'offer_cart_rung_label':  ('single_line_text_field', 'Buy [n] For [price]'),
            'offer_cart_nudge':       ('single_line_text_field',
                                       'Please add more than [n] items!'),
            'offer_cart_nudge_more':  ('single_line_text_field',
                                       'Add [n] more items for [price]!'),
            'offer_cart_action':      ('single_line_text_field', 'Add Now'),
            'offer_cart_action_more': ('single_line_text_field', 'Save More'),
            'offer_badge':            ('single_line_text_field', LABEL[fam]),
            'offer_promo_line':       ('single_line_text_field', LABEL[fam]),
        }
        for k, (ty, val) in fields.items():
            payload.append({'ownerId': node['id'], 'namespace': 'custom', 'key': k,
                            'type': ty, 'value': val})
        print('\n%-8s on /collections/%-16s ladder %s'
              % (fam, node['handle'], ladder(fam)))
        for t in titles:
            print('           keys on: %s' % t)

    for handle, (fam, title) in TIERS.items():
        node, prods = collection(sp, handle)
        if not node:
            print('MISSING offer collection %s' % handle)
            return 1
        print('%-20s %-8s %d products' % (handle, fam, len(prods)))
        for h, pid in prods.items():
            product_rows.append(h)
            for k, ty, val in (('offer_key', 'single_line_text_field', handle),
                               ('offer_collection', 'collection_reference', page[fam]['id']),
                               ('offer_cart_header', 'single_line_text_field', title)):
                payload.append({'ownerId': pid, 'namespace': 'custom', 'key': k,
                                'type': ty, 'value': val})

    print('\ncollections: %d   products: %d   metafield writes: %d'
          % (len(TIERS), len(product_rows), len(payload)))
    if not apply:
        print('(plan only - pass "apply" to write)')
        return 0

    # metafieldsSet is ALL-OR-NOTHING per batch: one bad value silently kills the other 24.
    # Measured this session. So a failed batch is retried one at a time to name the offender.
    wrote, failed = 0, []
    for i in range(0, len(payload), 25):
        batch = payload[i:i + 25]
        errs = sp.call(SET_M, {'m': batch})['metafieldsSet']['userErrors']
        if not errs:
            wrote += len(batch)
            continue
        print('   batch %d failed: %s' % (i // 25, errs[:2]))
        for one in batch:
            e = sp.call(SET_M, {'m': [one]})['metafieldsSet']['userErrors']
            if e:
                failed.append((one['key'], one['ownerId'], e))
            else:
                wrote += 1
    print('\nwrote %d of %d' % (wrote, len(payload)))
    for k, owner, e in failed:
        print('   FAILED %-24s %s  %s' % (k, owner, e))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
