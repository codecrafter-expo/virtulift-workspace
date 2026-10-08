# -*- coding: utf-8 -*-
"""Give each hl-* product Halara's own offer: metafields + the matching offer collection.

Offer labels come from _bsc_offers.json, extracted from each PDP's own payload and cross-checked
12/12 against an independent scrape of Halara's bestsellers grid.

IMPORTANT, and not a bug: only 14 of the 60 carry an offer on Halara. 11 of the 12 bestsellers do
(one genuinely has none), plus 3 siblings on "Limited Time Sale". The other 46 - almost all of them
plus-size / Capri / Warmth siblings - show no campaign offer on Halara, so none is invented here.

  python bsc_assign.py plan
  python bsc_assign.py apply
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.parse

import halara_common as hc
import upload_shopify_draft as U
from bsc_build import handle_for

OFFERS = json.loads(pathlib.Path('_bsc_offers.json').read_text(encoding='utf-8'))

# Halara label -> what this store is allowed to store.
# promo_text_short / offer_primary_label / offer_type / offer_secondary_label are CHOICE-VALIDATED
# metafields; writing Halara's raw string fails. pdp_promo_text is free text, so that one carries
# Halara's wording verbatim - which is what the shopper actually reads.
SPEC = {
    'Buy 2, Get 1 Free': dict(
        collection='buy-2-get-1-free', short='Buy 2 Get 1 free', primary='Buy 2 Get 1 free',
        otype='buy_x_get_y', q1=3, secondary='Buy 4 Get 2 Free', q2=6),
    'Buy 2 For $59, 4 For $118': dict(
        collection='buy-2-for-59', short='Buy 2 for $59', primary='Buy 2 for $59',
        otype='bundle_price', q1=2, secondary='Add 4 for $118', q2=4),
    'Buy 2 For $69 ,4 For $138': dict(
        collection='buy-2-for-69', short='Buy 2 for $69', primary='Buy 2 for $69',
        otype='bundle_price', q1=2, secondary='Add 4 for $138', q2=4),
    'Buy 2 For $69, 4 For $138': dict(
        collection='buy-2-for-69', short='Buy 2 for $69', primary='Buy 2 for $69',
        otype='bundle_price', q1=2, secondary='Add 4 for $138', q2=4),
    'Buy 2, 10% Off | Buy 3, 20% Off': dict(
        collection='buy-2-10-off-buy-3-20-off', short='Buy 2, 10% Off | Buy 3, 20% Off',
        primary=None,                      # not in offer_primary_label's choice list
        otype='bundle_price', q1=2, secondary='Shop eligible styles', q2=3),
    'Limited Time Sale': dict(
        collection='limited-time-sale', short=None, primary=None,
        otype=None, q1=0, secondary=None, q2=0),
}


def client():
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    return U.Shopify(s, t, U.API_VERSION)


def load_products(sp):
    Q = """
    query($c: String) {
      products(first: 60, after: $c, query: "handle:hl-*") {
        pageInfo { hasNextPage endCursor }
        edges { node { id handle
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
    # Key by custom.pdp_source_slug, NOT by a recomputed handle: 32 handles were renamed to strip
    # "halara", so handle_for(slug) no longer matches what is live.
    out = {}
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        src = (mf.get('pdp_source_slug') or '').strip()
        if src:
            out[src.lower()] = p
        out['#handle:' + p['handle']] = p
    return out


def collection_ids(sp, handles):
    out = {}
    for h in handles:
        e = sp.call('{collections(first:1,query:"handle:%s"){edges{node{id handle title}}}}' % h
                    )['collections']['edges']
        out[h] = e[0]['node'] if e else None
    return out


def plan_rows():
    rows = []
    for slug, info in OFFERS.items():
        lab = info.get('label')
        if not lab or lab not in SPEC:
            continue
        sp_ = SPEC[lab]
        rows.append(dict(sp_, slug=slug, label=lab))
    return rows


def cmd_plan(argv):
    rows = plan_rows()
    print('%-56s %-30s %s' % ('STORE HANDLE', 'OFFER', 'COLLECTION'))
    print('-' * 112)
    for r in rows:
        print('%-58s %-30s %s' % (r['slug'][:56], r['label'][:28], r['collection']))
    print()
    print('%d of %d products carry a Halara offer; %d do not and are left alone.'
          % (len(rows), len(OFFERS), len(OFFERS) - len(rows)))


def cmd_apply(argv):
    sp = client()
    rows = plan_rows()
    prods = load_products(sp)

    wanted = sorted({r['collection'] for r in rows})
    cols = collection_ids(sp, wanted)
    for h, c in cols.items():
        if c is None:
            r = sp.call("""mutation($i:CollectionInput!){collectionCreate(input:$i){
                    collection{id handle title} userErrors{field message}}}""",
                        {'i': {'handle': h, 'title': h.replace('-', ' ').title(), 'sortOrder': 'MANUAL'}})
            ue = r['collectionCreate']['userErrors']
            if ue:
                print('  could not create collection %s: %s' % (h, ue[:1]))
            else:
                cols[h] = r['collectionCreate']['collection']
                print('  created collection', h)

    MSET = """mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){
        metafields{key} userErrors{field message}}}"""
    ADD = """mutation($id:ID!,$p:[ID!]!){collectionAddProducts(id:$id,productIds:$p){
        userErrors{field message}}}"""

    by_coll = {}
    meta_ok = 0
    for r in rows:
        p = prods.get(urllib.parse.unquote(r['slug']).lower())
        if not p:
            print('  MISSING product for slug', r['slug'][:58])
            continue
        cid = (cols.get(r['collection']) or {}).get('id')
        mfs = [{'namespace': 'custom', 'key': 'pdp_promo_text',
                'type': 'single_line_text_field', 'value': r['label']}]
        if r.get('short'):
            mfs.append({'namespace': 'custom', 'key': 'promo_text_short',
                        'type': 'list.single_line_text_field', 'value': json.dumps([r['short']])})
        if r.get('primary'):
            mfs.append({'namespace': 'custom', 'key': 'offer_primary_label',
                        'type': 'list.single_line_text_field', 'value': json.dumps([r['primary']])})
        if r.get('otype'):
            mfs.append({'namespace': 'custom', 'key': 'offer_type',
                        'type': 'list.single_line_text_field', 'value': json.dumps([r['otype']])})
        if r.get('q1'):
            mfs.append({'namespace': 'custom', 'key': 'offer_quantity_primary',
                        'type': 'number_integer', 'value': str(r['q1'])})
        if r.get('q2'):
            mfs.append({'namespace': 'custom', 'key': 'offer_quantity_secondary',
                        'type': 'number_integer', 'value': str(r['q2'])})
        if r.get('secondary'):
            mfs.append({'namespace': 'custom', 'key': 'offer_secondary_label',
                        'type': 'single_line_text_field', 'value': r['secondary']})
        if cid:
            mfs.append({'namespace': 'custom', 'key': 'offer_collection',
                        'type': 'collection_reference', 'value': cid})
            mfs.append({'namespace': 'custom', 'key': 'pdp_promo_collection',
                        'type': 'collection_reference', 'value': cid})
            by_coll.setdefault(cid, []).append(p['id'])

        res = sp.call(MSET, {'m': [dict(m, ownerId=p['id']) for m in mfs]})
        ue = res['metafieldsSet']['userErrors']
        if ue:
            print('  metafield ERR', r['handle'][:44], ue[:1])
        else:
            meta_ok += 1

    print('offer metafields written on %d/%d products' % (meta_ok, len(rows)))
    for cid, pids in by_coll.items():
        res = sp.call(ADD, {'id': cid, 'p': pids})
        ue = res['collectionAddProducts']['userErrors']
        name = next((h for h, c in cols.items() if c and c['id'] == cid), cid)
        print('  %-30s +%d products %s' % (name, len(pids), ue or ''))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    {'plan': cmd_plan, 'apply': cmd_apply}[cmd](sys.argv[2:])
