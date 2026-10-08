# -*- coding: utf-8 -*-
"""Rebuild the buy-box option groups so they match Halara's PDP exactly.

Halara renders THREE labelled groups, not one:

  Warmth  Standard
    [ Standard ] [ Medium Warm (23F~41F) > ]        <- sizeGroupSpu combinationType "Warmth"
  Length  Regular
    [ Regular (5'3"-5'7") ] [ Petite (5'0"-5'3") ] ... [ Capri > ]
                                                    <- colour.sizeGroup (in-product, with
                                                       otherLabel = the height range)
                                                     + sizeGroupSpu "Length" items as link tiles
  Select Size (US)
    [ XS(0/2) ] ... [ XL(16) ] [ 1X > ] [ 2X > ] [ 3X > ]

Our build collapsed the middle one to "Size Type" with no ranges, in the wrong order, and dropped
Capri and Medium Warm out of their groups into unlabelled orphan tiles underneath.

This writes, per product:
  custom.pdp_axis_label      "Length" (Halara's own heading for the in-product axis)
  custom.pdp_axis_order      axis values in HALARA's order (Regular first, not alphabetical)
  custom.pdp_axis_sublabels  {"Regular": "5'3\"-5'7\"", ...}
  custom.pdp_warmth_current  the warmth value THIS product is
  custom.pdp_warmth_links    [{label, otherLabel, handle, current, exists}]
  custom.pdp_length_links    [{label, handle, exists, variant_id?}]  (unchanged shape, refreshed)
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import bsc_option_policy as OPT
import halara_common as hc
import upload_shopify_draft as U
from bsc_build import handle_for

# 32 handles were renamed to strip the competitor's name. handle_for() recomputes from the Halara
# slug and therefore still returns the PRE-rename handle, which made every sibling tile pointing at
# one of those 32 resolve to a handle that no longer exists -> exists:false -> the tile silently
# vanished from the picker (Pedal Pusher and 9 inches were missing on the UltraSculpt leggings).
# Always resolve through the rename map.
_RENAME = {}
_rp = pathlib.Path('_handle_rename.json')
if _rp.exists():
    _RENAME = json.loads(_rp.read_text(encoding='utf-8'))


def resolve_handle(halara_handle):
    h = handle_for(halara_handle)
    return _RENAME.get(h, h)

CACHE = pathlib.Path('halara_cache')

# Halara omits otherLabel on some PDPs but the fit-height ranges are brand-consistent wherever it
# does supply them (measured across all 60 cached pages: Regular 5'3"-5'7" x116 and no other
# value, Petite 5'0"-5'3" x83, Tall 5'7"-5'11" x77, Extra Tall 5'11"-6'3" x31, Ultra Tall
# 6'3"-6'7" x8). Extra Petite carries NO range anywhere, so it correctly stays blank.
# Warmth temperatures are NOT canonicalised - Light Warm is 41F~59F on some products and
# 32F~50F on others, so those stay per-product.
HEIGHT_RANGE = {
    "Regular": "5'3\"-5'7\"",
    "Petite": "5'0\"-5'3\"",
    "Tall": "5'7\"-5'11\"",
    "Extra Tall": "5'11\"-6'3\"",
    "Ultra Tall": "6'3\"-6'7\""
}
OPEN_TAG = b'<script id="__NEXT_DATA__"'


def goods_of(slug: str):
    safe = re.sub(r'[^A-Za-z0-9._-]', '_', slug)[:150]
    p = CACHE / (safe + '.html')
    if not p.exists():
        return None
    b = p.read_bytes()
    i = b.find(OPEN_TAG)
    if i < 0:
        return None
    st = b.find(b'>', i) + 1
    en = b.find(b'</script>', st)
    try:
        j = json.loads(b[st:en].decode('utf-8', 'replace'))
    finally:
        del b
    return (j.get('props', {}).get('pageProps', {})
             .get('dataResult', {}).get('props', {}).get('reqGoodsBasicInfo'))


def extract(slug: str, known: set):
    g = goods_of(slug)
    if not g:
        return None

    # in-product axis, in Halara's own order, with the height range sub-label
    order, sub = [], {}
    for c in (g.get('colors') or []):
        for sg in (c.get('sizeGroup') or []):
            lab = sg.get('label')
            if lab and lab not in sub:
                order.append(lab)
                sub[lab] = (sg.get('otherLabel') or '').strip()

    fams = {}
    for blk in (g.get('sizeGroupSpu') or []):
        kind = (blk.get('combinationType') or 'Other')
        rows = []
        for it in (blk.get('items') or []):
            h = it.get('handle')
            if not h:
                continue
            target = resolve_handle(h)
            rows.append({'label': it.get('label'), 'otherLabel': (it.get('otherLabel') or '').strip(),
                         'handle': target, 'current': bool(it.get('current')),
                         'sold_out': bool(it.get('soldOut')), 'exists': target in known})
        fams[kind] = rows

    warmth = fams.get('Warmth') or []
    cur = next((r['label'] for r in warmth if r['current']), None)
    return {'axis_label': 'Length', 'order': order, 'sublabels': sub,
            'warmth': warmth, 'warmth_current': cur,
            'length': [r for r in (fams.get('Length') or [])]}


def client():
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    return U.Shopify(s, t, U.API_VERSION)


LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle options { name optionValues { name } }
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""
MSET = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } }
}
"""


def main(argv):
    apply = 'apply' in argv
    sp = client()
    cur, rows = None, []
    while True:
        r = sp.call(LIST_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']
    known = {p['handle'] for p in rows}
    print('products: %d' % len(rows))

    wrote = skipped = 0
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        slug = (mf.get('pdp_source_slug') or '').strip()
        data = extract(slug, known) if slug else None
        if not data:
            skipped += 1
            continue

        axis_opt = next((o for o in p['options']
                         if o['name'] not in ('Color', 'Size')), None)
        live_vals = {v['name'] for v in axis_opt['optionValues']} if axis_opt else set()
        order = [v for v in data['order'] if v in live_vals]
        order += [v for v in live_vals if v not in order]

        payload = [
            {'namespace': 'custom', 'key': 'pdp_axis_label',
             'type': 'single_line_text_field', 'value': data['axis_label']},
            {'namespace': 'custom', 'key': 'pdp_axis_order',
             'type': 'json', 'value': json.dumps(order, ensure_ascii=False)},
            {'namespace': 'custom', 'key': 'pdp_axis_sublabels',
             'type': 'json', 'value': json.dumps(
                 {k: v for k, v in data['sublabels'].items() if k in live_vals and v},
                 ensure_ascii=False)},
        ]
        # bsc_option_policy is the merchandising veto: a product may be curated to show fewer
        # tiles than Halara does. Applied HERE, on the way out, so a full rebuild converges on the
        # curated list rather than restoring everything - without it a trim lasts until the next run.
        warm_rows = OPT.curate(p['handle'], 'warmth', data['warmth'])
        len_rows = OPT.curate(p['handle'], 'length',
                              [r for r in data['length'] if not r['current']])

        # Suppression has to be WRITTEN, not skipped. The original `if data['warmth']:` guard emits
        # no metafield for an empty list, which would leave the very tiles the policy just removed
        # sitting on the product. A curated family therefore always writes, even when empty.
        if data['warmth'] or OPT.is_curated(p['handle'], 'warmth'):
            payload.append({'namespace': 'custom', 'key': 'pdp_warmth_links',
                            'type': 'json', 'value': json.dumps(warm_rows, ensure_ascii=False)})
        if data['warmth_current']:
            payload.append({'namespace': 'custom', 'key': 'pdp_warmth_current',
                            'type': 'single_line_text_field', 'value': data['warmth_current']})
        if data['length'] or OPT.is_curated(p['handle'], 'length'):
            payload.append({'namespace': 'custom', 'key': 'pdp_length_links',
                            'type': 'json', 'value': json.dumps(len_rows, ensure_ascii=False)})

        if not apply:
            if wrote < 3:
                print('\n%s' % p['handle'][:70])
                print('   axis order :', order)
                print('   sublabels  :', json.dumps(payload[2]['value'])[:150])
                print('   warmth cur :', data['warmth_current'], '| links:', len(data['warmth']))
                print('   length lnks:', len([r for r in data['length'] if not r['current']]))
            wrote += 1
            continue

        res = sp.call(MSET, {'m': [dict(m, ownerId=p['id']) for m in payload]})
        ue = res['metafieldsSet']['userErrors']
        if ue:
            print('  ERR', p['handle'][:44], ue[:1])
        else:
            wrote += 1
    print('\n%s %d products   (skipped %d with no cached source)'
          % ('wrote' if apply else 'would write', wrote, skipped))


if __name__ == '__main__':
    main(sys.argv[1:])
