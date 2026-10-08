# -*- coding: utf-8 -*-
"""Does every sibling tile land where HALARA sends it, in Halara's order?

Independent of the code that wrote the links: ground truth is re-derived here from Halara's own
reqGoodsBasicInfo (sizeGroupSpu -> Length/Inseam/Warmth families, mappingSpus -> plus sizes), and
the Halara-slug -> my-handle join comes from each product's stored custom.pdp_source_slug rather
than from handle_for() / _handle_rename.json.

Tiles are compared as ORDERED LISTS, never through a dict keyed by label. Halara ships genuine
duplicate labels - several products carry two tiles both reading "Extra Warm" (same temperature
range, different garments), and two labels can share one destination ("7/8 Length" and
"Full Length" both open the 7/8 product). A label-keyed dict silently collapses those and
reports a phantom WRONG DESTINATION, which is exactly what an earlier version of this script did.

  python _verify_destinations.py            # cached Halara HTML
  python _verify_destinations.py --live     # re-fetch all 60 from halara.com first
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

LIVE = '--live' in sys.argv

# Halara names the cross-product length axis "Length" on most products and "Inseam" on nine of
# them; both land in the same metafield here, because no product carries both.
FAM_OF = {'length': 'length', 'inseam': 'length', 'warmth': 'warmth', 'plus': 'plus'}
FAMKEY = {'length': 'pdp_length_links', 'warmth': 'pdp_warmth_links', 'plus': 'pdp_plus_size_links'}


def canon(s):
    """Join key for a Halara slug, applied identically to both sides.

    The same garment is spelled three ways across the sources: Halara's JSON keeps the trademark
    sign, my stored pdp_source_slug transliterated it to "tm", and some slugs are camelCase with
    no separators. Verified non-lossy: the 60 cache files yield 60 distinct keys.
    """
    if not s:
        return ''
    s = unicodedata.normalize('NFKC', s).strip().lower()
    s = s.replace('™', '').replace('®', '')
    return re.sub(r'tm', '', re.sub(r'[^a-z0-9]', '', s))


def halara_graph():
    out = {}
    for f in sorted(glob.glob('halara_cache/*.html')):
        html = io.open(f, 'rb').read().decode('utf-8', 'replace')
        try:
            props = hn.parse_props(html)
        except Exception as e:
            print('  parse failed %s: %s' % (os.path.basename(f)[:50], e))
            continue
        b = (props or {}).get('reqGoodsBasicInfo') or {}
        fams = {}
        for g in (b.get('sizeGroupSpu') or []):
            fam = FAM_OF.get((g.get('combinationType') or '').strip().lower())
            if not fam:
                continue
            for it in (g.get('items') or []):
                if it.get('current'):
                    continue
                fams.setdefault(fam, []).append(
                    ((it.get('label') or '').strip(), canon(it.get('handle'))))
        for m in (b.get('mappingSpus') or []):
            fams.setdefault('plus', []).append(
                ((m.get('label') or '').strip(), canon(m.get('handle'))))
        out[canon(os.path.basename(f)[:-5])] = fams
    return out


LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { handle status
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""


def mine():
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)
    cur, rows = None, []
    while True:
        r = sp.call(LIST_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']
    out = {}
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        links = {}
        for fam, key in FAMKEY.items():
            try:
                rs = json.loads(mf.get(key) or 'null') or []
            except Exception:
                rs = []
            links[fam] = [r for r in rs if not r.get('current')]
        out[p['handle']] = {'status': p['status'], 'src': canon(mf.get('pdp_source_slug')),
                            'links': links, 'axis_label': mf.get('pdp_axis_label') or ''}
    return out


def main():
    if LIVE:
        print('re-fetching all 60 PDPs from halara.com ...')
        n = 0
        for f in sorted(glob.glob('halara_cache/*.html')):
            try:
                hn.get(os.path.basename(f)[:-5], use_cache=False)
                n += 1
            except Exception as e:
                print('   refresh failed %-46s %s' % (os.path.basename(f)[:44], str(e)[:60]))
        print('refreshed %d/60\n' % n)

    H, M = halara_graph(), mine()
    slug2handle = {v['src']: k for k, v in M.items() if v['src']}
    live = {h for h, v in M.items() if v['status'] == 'ACTIVE'}
    print('halara PDPs parsed : %d   (distinct join keys: %d)' % (len(H), len(set(H))))
    print('my products        : %d   (joined: %d, active: %d)'
          % (len(M), sum(1 for v in M.values() if v['src'] in H), len(live)))

    tot = ok = 0
    missing = extra = wrongdest = order = offcat = 0
    problems = []
    for handle, p in sorted(M.items()):
        fams = H.get(p['src'])
        if fams is None:
            problems.append((handle, '-', '-', 'NO HALARA SOURCE for this product', '-', '-'))
            continue
        for fam in ('length', 'warmth', 'plus'):
            want = []
            for label, dest in fams.get(fam, []):
                exp = slug2handle.get(dest)
                if exp is None:
                    offcat += 1
                    continue
                want.append((label, exp))
            have = [((r.get('label') or '').strip(), r.get('handle'))
                    for r in p['links'].get(fam, []) if r.get('exists')]
            tot += len(want)

            # content as multisets, so duplicate labels are preserved, not collapsed
            wsort, hsort = sorted(want), sorted(have)
            if wsort == hsort:
                ok += len(want)
                if want != have:
                    order += 1
                    problems.append((handle, fam, '-', 'ORDER differs from Halara',
                                     ' > '.join(l for l, _ in want)[:44],
                                     ' > '.join(l for l, _ in have)[:44]))
                continue
            wc, hcnt = {}, {}
            for x in want:
                wc[x] = wc.get(x, 0) + 1
            for x in have:
                hcnt[x] = hcnt.get(x, 0) + 1
            for x in sorted(set(wc) | set(hcnt)):
                d = wc.get(x, 0) - hcnt.get(x, 0)
                if d > 0:
                    lab_have = [h for l, h in have if l == x[0]]
                    if lab_have:
                        wrongdest += d
                        problems.append((handle, fam, x[0], 'WRONG DESTINATION',
                                         x[1][:42], (lab_have[0] or '')[:42]))
                    else:
                        missing += d
                        problems.append((handle, fam, x[0], 'tile MISSING', x[1][:42], '-'))
                elif d < 0 and not any(l == x[0] for l, _ in want):
                    extra += -d
                    problems.append((handle, fam, x[0], 'EXTRA tile Halara does not show',
                                     '-', (x[1] or '')[:42]))
            ok += sum(min(wc.get(x, 0), hcnt.get(x, 0)) for x in wc)

    print()
    print('tiles compared against Halara : %d' % tot)
    print('   land on the right product  : %d' % ok)
    print('   MISSING                    : %d' % missing)
    print('   WRONG DESTINATION          : %d' % wrongdest)
    print('   EXTRA                      : %d' % extra)
    print('   families in the wrong ORDER: %d' % order)
    print('   Halara targets outside my 60: %d (correctly not rendered)' % offcat)
    print('   total problems              : %d' % len(problems))
    if problems:
        print()
        for x in problems[:40]:
            print('   %-44s %-7s %-12s %-33s %-44s %s'
                  % (x[0][:42], x[1], str(x[2])[:10], x[3], str(x[4])[:42], x[5]))
    json.dump(problems, io.open('_dest_problems.json', 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print('\nwrote _dest_problems.json (%d)' % len(problems))


main()
