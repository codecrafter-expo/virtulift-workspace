# -*- coding: utf-8 -*-
"""Make every hl-* handle readable.

Some Halara source slugs are camelCase with no separators
(HalaraUltraSculptSoCinchedHighWaistedScrunchButtLiftingTummyControlSidePocketShapingWorkoutBikerShorts9-10-958).
hc.slugify() only lowercases, so those became one unbroken 100-character run - bad for SEO, bad to
share, and visibly inconsistent beside the readable ones.

Recover the word boundaries from the ORIGINAL slug (custom.pdp_source_slug still has the camelCase),
keeping the brand compounds whole so the result matches the handles built from dashed slugs:
UltraSculpt -> ultrasculpt, SoCinched -> socinched, not ultra-sculpt / so-cinched.

  python bsc_handles.py plan
  python bsc_handles.py apply     # renames + records old->new in _handle_rename.json
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import halara_common as hc
import upload_shopify_draft as U

# compounds Halara treats as one brand word; keep them unsplit so the output matches the
# handles that were generated from already-dashed slugs
BRAND = ['UltraSculpt', 'SoCinched', 'HalaraMagic', 'SoftlyZero', 'Breezeful',
         'Cloudful', 'EcoCloudful', 'DayStretch']


def readable(slug: str) -> str:
    s = slug
    for b in BRAND:                                   # protect brand compounds
        s = re.sub(re.escape(b), '\x00' + b.lower() + '\x00', s, flags=re.I)
    parts = []
    for chunk in s.split('\x00'):
        if not chunk:
            continue
        if chunk.islower() and chunk.isalpha():       # a protected brand token
            parts.append(chunk)
            continue
        c = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '-', chunk)      # fooBar -> foo-Bar
        c = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])', '-', c)        # HTTPServer -> HTTP-Server
        c = re.sub(r'(?<=[A-Za-z])(?=\d)', '-', c)             # shorts9 -> shorts-9
        parts.append(c)
    s = '-'.join(parts)
    # Halara's own slugs glue connectors on ("JeanswithPockets"), which no camelCase rule can
    # see because the 'w' is lowercase. Split the handful that actually occur.
    for conn in ('with', 'and', 'for'):
        s = re.sub(r'(?<=[a-z])' + conn + r'(?=[A-Z-])', '-' + conn + '-', s)
    s = re.sub(r'halaramagic', '', s, flags=re.I)
    s = re.sub(r'halara', '', s, flags=re.I)
    s = hc.slugify(s)
    s = re.sub(r'-{2,}', '-', s).strip('-')
    return ('hl-' + s)[:255]


def longest_run(h: str) -> int:
    return max((len(x) for x in re.split(r'[-0-9]+', h)), default=0)


def client():
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    return U.Shopify(s, t, U.API_VERSION)


Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle title
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } } }
}
"""
UPD = """
mutation($i: ProductInput!) {
  productUpdate(input: $i) { product { handle } userErrors { field message } }
}
"""


def main(argv):
    apply = 'apply' in argv
    sp = client()
    cur, rows = None, []
    while True:
        r = sp.call(Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']

    taken = {p['handle'] for p in rows}
    plan = []
    for p in rows:
        if longest_run(p['handle']) <= 24:
            continue
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        src = (mf.get('pdp_source_slug') or '').strip()
        if not src:
            print('  no source slug, skipping:', p['handle'][:60])
            continue
        new = readable(src)
        base, n = new, 2
        while new in taken and new != p['handle']:
            new = '%s-%d' % (base, n)
            n += 1
        if new == p['handle']:
            continue
        taken.add(new)
        plan.append((p['id'], p['handle'], new))

    print('%d of %d handles need rewriting\n' % (len(plan), len(rows)))
    for _id, old, new in plan:
        print('   run %-3d %s' % (longest_run(old), old[:92]))
        print('        -> %s' % new[:92])

    if not apply:
        print('\n(plan only - pass "apply" to rename)')
        return

    rp = pathlib.Path('_handle_rename.json')
    mapping = json.loads(rp.read_text(encoding='utf-8')) if rp.exists() else {}
    done = 0
    for pid, old, new in plan:
        r = sp.call(UPD, {'i': {'id': pid, 'handle': new}})
        ue = r['productUpdate']['userErrors']
        if ue:
            print('  ERR', old[:50], ue[:1])
            continue
        # keep every historical handle pointing at the current one
        for k, v in list(mapping.items()):
            if v == old:
                mapping[k] = new
        mapping[old] = new
        done += 1
    rp.write_text(json.dumps(mapping, indent=1, ensure_ascii=False), encoding='utf-8')
    print('\nrenamed %d; rename map now holds %d entries' % (done, len(mapping)))


if __name__ == '__main__':
    main(sys.argv[1:])
