# -*- coding: utf-8 -*-
"""Halara names the cross-product length axis "Inseam" on some products, and bsc_axis.py dropped it.

bsc_axis.py collects every sizeGroupSpu block into `fams` keyed by combinationType, then only ever
reads fams['Warmth'] and fams['Length'] - so on the 9 products where Halara calls that axis
"Inseam" the sibling tiles were parsed and silently thrown away. 20 tiles never rendered.

Inseam is not a fifth family: no product in the catalogue carries BOTH a Length group and an
Inseam group, and on halara.com the group heading for those products literally reads "Inseam"
(verified live on high-waisted-side-pocket-plus-size-shaping-training-capri-leggings). So it is
the same axis under a different heading, and it maps onto the same metafields the Length axis
already uses - custom.pdp_length_links for the tiles, custom.pdp_axis_label for the heading.
No theme change is needed: those products already carry a Shopify option named "Length", which is
what the axis block gates on, and the block prints pdp_axis_label as its heading.

  python bsc_inseam.py plan            # show what would change, from cached Halara data
  python bsc_inseam.py plan --live     # re-fetch the affected PDPs first
  python bsc_inseam.py apply --live    # write it
"""
from __future__ import annotations

import glob
import io
import json
import os
import re
import sys
import unicodedata

import halara_common as hc
import halara_next as hn
import upload_shopify_draft as U

FAMILY = 'Inseam'


def canon(s):
    """Reduce a Halara slug to a join key.

    The same garment is spelled differently across sources - Halara's JSON keeps the trademark
    sign, my stored pdp_source_slug transliterated it to "tm", and some slugs are camelCase with
    no separators. Applied identically to both sides so the collapse cannot favour one source.
    """
    if not s:
        return ''
    s = unicodedata.normalize('NFKC', s).strip().lower()
    s = s.replace('™', '').replace('®', '')
    return re.sub(r'tm', '', re.sub(r'[^a-z0-9]', '', s))


def halara_inseam(live=False):
    """{canon(source slug): [raw items]} for every cached PDP carrying an Inseam group."""
    out = {}
    for f in sorted(glob.glob('halara_cache/*.html')):
        slug = os.path.basename(f)[:-5]
        html = io.open(f, 'rb').read().decode('utf-8', 'replace')
        props = hn.parse_props(html)
        b = (props or {}).get('reqGoodsBasicInfo') or {}
        kinds = [(g.get('combinationType') or '').strip() for g in (b.get('sizeGroupSpu') or [])]
        if FAMILY not in kinds:
            continue
        if live:
            try:
                hn.get(slug, use_cache=False)
                html = io.open(f, 'rb').read().decode('utf-8', 'replace')
                b = (hn.parse_props(html) or {}).get('reqGoodsBasicInfo') or {}
            except Exception as e:
                print('   live refresh FAILED %-46s %s' % (slug[:44], str(e)[:60]))
        for g in (b.get('sizeGroupSpu') or []):
            if (g.get('combinationType') or '').strip() == FAMILY:
                out[canon(slug)] = g.get('items') or []
    return out


LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle status
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""
SET_M = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { userErrors { field message } }
}
"""


def main(argv):
    apply = 'apply' in argv
    live = '--live' in argv

    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)
    cur, rows = None, []
    while True:
        r = sp.call(LIST_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']

    prod = {}
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        prod[canon(mf.get('pdp_source_slug'))] = (p, mf)
    slug2handle = {k: v[0]['handle'] for k, v in prod.items()}
    live_set = {v[0]['handle'] for v in prod.values() if v[0]['status'] == 'ACTIVE'}

    src = halara_inseam(live=live)
    print('products with an Inseam group: %d%s\n' % (len(src), '  (live-refreshed)' if live else ''))

    payload, planned = [], 0
    for key, items in sorted(src.items()):
        if key not in prod:
            print('   NO MATCHING PRODUCT for %s' % key[:60])
            continue
        p, mf = prod[key]
        built = []
        for it in items:
            if it.get('current'):
                continue
            dest = slug2handle.get(canon(it.get('handle')))
            built.append({
                'label': (it.get('label') or '').strip(),
                'otherLabel': (it.get('otherLabel') or '').strip(),
                'handle': dest or '',
                'current': False,
                'sold_out': bool(it.get('soldOut')),
                'exists': bool(dest and dest in live_set),
            })
        old = json.loads(mf.get('pdp_length_links') or '[]')
        oldlabel = mf.get('pdp_axis_label') or ''
        new_json = json.dumps(built, ensure_ascii=False)
        changed = (json.dumps(old, ensure_ascii=False) != new_json) or (oldlabel != FAMILY)
        print('%-56s  %d stored -> %d tiles   heading %r -> %r%s'
              % (p['handle'][:54], len(old), len(built), oldlabel, FAMILY,
                 '' if changed else '   (already correct)'))
        for b in built:
            print('      %-14s %-8s exists=%-5s %s'
                  % (b['label'], b['otherLabel'] or '-', b['exists'], (b['handle'] or '(none)')[:62]))
        if not changed:
            continue
        planned += 1
        payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': 'pdp_length_links',
                        'type': 'json', 'value': new_json})
        payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': 'pdp_axis_label',
                        'type': 'single_line_text_field', 'value': FAMILY})

    print('\nproducts needing a change: %d   metafield writes: %d' % (planned, len(payload)))
    if not apply:
        print('(plan only - pass "apply" to write)')
        return
    for i in range(0, len(payload), 25):
        r = sp.call(SET_M, {'m': payload[i:i + 25]})
        for e in r['metafieldsSet']['userErrors']:
            print('   ERR', e)
    print('wrote %d metafields across %d products' % (len(payload), planned))


if __name__ == '__main__':
    main(sys.argv[1:])
