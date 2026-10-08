# -*- coding: utf-8 -*-
"""Trim the PDP's synthesized option tiles on named products, so the shopper has fewer decisions.

WHY THIS IS A DATA CHANGE AND NOT A THEME CHANGE. On these products "Warmth" is not a Shopify
variant option at all, and neither are most of the "Length" tiles. The real options are
Color / Length / Size, and Length already has exactly two values - "7/8 Length" and "Full Length".
Everything else in those two rows is SYNTHESIZED by
sections/shopdev-halara-legging-product-page-new.liquid out of two json metafields:

    custom.pdp_warmth_links   -> the whole Warmth row. The section wraps it in
                                 {%- if bsc_warm != blank and bsc_warm.size > 0 -%}, so an empty
                                 list removes the row, heading and all.
    custom.pdp_length_links   -> sibling-product tiles APPENDED to the real Length values, each
                                 rendered only when `l.exists and l.current != true`.

So trimming the lists is enough, and it touches nothing else: no variant is deleted, no inventory
moves, no other product changes, and no theme file is edited - which is what keeps the blast radius
to exactly the products named here.

Each entry is {label, otherLabel, handle, current, sold_out, exists}. Entries are FILTERED, never
rebuilt, so every field the renderer reads survives untouched.

REVERT RISK, and it is real: these lists are generated, not hand-written. If the generator is re-run
over these products it will restore the dropped tiles. The backup this script writes is the undo;
`--restore <file>` replays it.

  python bsc_trim_option_links.py plan
  python bsc_trim_option_links.py apply
  python bsc_trim_option_links.py --restore _option_links_backup-<stamp>.json
"""
from __future__ import annotations

import io
import json
import sys
import time

import bsc_option_policy as OPT
import halara_common as hc
import upload_shopify_draft as U

# The rules live in bsc_option_policy, which the GENERATORS (bsc_axis.py, bsc_meta.py) also apply,
# so a rebuild converges on the same answer this script writes. Nothing to configure here.
TARGETS = sorted(OPT.CURATION)


GET = """
query($h: String!) {
  productByHandle(handle: $h) {
    id title handle
    options { name position values }
    ll: metafield(namespace: "custom", key: "pdp_length_links") { value }
    wl: metafield(namespace: "custom", key: "pdp_warmth_links") { value }
  }
}
"""
SET = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { userErrors { field message } }
}
"""


def real_lengths(p):
    for o in p['options']:
        if o['name'].strip().lower() == 'length':
            return list(o['values'])
    return []


def load(sp, handle):
    p = sp.call(GET, {'h': handle})['productByHandle']
    if not p:
        raise SystemExit('no such product: %s' % handle)
    for key, field in (('ll', 'length'), ('wl', 'warmth')):
        raw = (p[key] or {}).get('value')
        p[field] = json.loads(raw) if raw else None
    return p


def write(sp, rows):
    """metafieldsSet is all-or-nothing per batch, so a failure is retried singly to name the culprit."""
    errs = sp.call(SET, {'m': rows})['metafieldsSet']['userErrors']
    if not errs:
        return len(rows), []
    bad = []
    done = 0
    for one in rows:
        e = sp.call(SET, {'m': [one]})['metafieldsSet']['userErrors']
        if e:
            bad.append((one['key'], e))
        else:
            done += 1
    return done, bad


def main(argv):
    if '--restore' in argv:
        path = argv[argv.index('--restore') + 1]
        s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
        sp = U.Shopify(s, t, U.API_VERSION)
        snap = json.load(io.open(path, encoding='utf-8'))
        rows = []
        for h, rec in snap.items():
            for key, field in (('pdp_length_links', 'length'), ('pdp_warmth_links', 'warmth')):
                if rec.get(field) is None:
                    continue
                rows.append({'ownerId': rec['id'], 'namespace': 'custom', 'key': key,
                             'type': 'json', 'value': json.dumps(rec[field])})
        done, bad = write(sp, rows)
        print('restored %d of %d metafields from %s' % (done, len(rows), path))
        for k, e in bad:
            print('   FAILED %s %s' % (k, e))
        return 1 if bad else 0

    apply = 'apply' in argv
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)

    snapshot, payload = {}, []
    for handle in TARGETS:
        p = load(sp, handle)
        snapshot[handle] = {'id': p['id'], 'title': p['title'],
                            'length': p['length'], 'warmth': p['warmth']}
        real = real_lengths(p)

        print('=' * 94)
        print('%s\n  %s' % (p['title'], handle))
        print('  real Length option values (UNTOUCHED): %s' % real)

        for family, key, field in (('length', 'pdp_length_links', 'length'),
                                   ('warmth', 'pdp_warmth_links', 'warmth')):
            if not OPT.is_curated(handle, family):
                have = p[field]
                print('  %-18s %s (not curated - left alone)'
                      % (key + ':', '%d entries' % len(have) if have else 'unset'))
                continue

            rows = p[field] or []
            kept = OPT.curate(handle, family, rows)
            stale = OPT.audit(handle, family, rows, also_present=real if family == 'length' else ())
            print('  %-18s %d -> %d%s' % (key + ':', len(rows), len(kept),
                                          '   (row disappears entirely)' if not kept else ''))
            for e in rows:
                mark = 'KEEP' if e in kept else 'DROP'
                print('      %s  %-14s %s' % (mark, e.get('label'), e.get('otherLabel') or ''))
            for lbl in stale:
                print('      NOTE: policy allows %r but no such tile is generated' % lbl)

            if kept != rows:
                payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': key,
                                'type': 'json', 'value': json.dumps(kept)})

        shown = real + [e.get('label') for e in OPT.curate(handle, 'length', p['length'] or [])] \
            if OPT.is_curated(handle, 'length') else real + [e.get('label') for e in (p['length'] or [])]
        print('  => Length row will show: %s' % shown)

    print('=' * 94)
    print('metafield writes: %d' % len(payload))
    if not apply:
        print('(plan only - pass "apply" to write)')
        return 0

    stamp = time.strftime('%Y%m%d-%H%M%S')
    path = '_option_links_backup-%s.json' % stamp
    io.open(path, 'w', encoding='utf-8').write(json.dumps(snapshot, indent=1))
    print('backup written: %s   (undo with --restore %s)' % (path, path))

    done, bad = write(sp, payload)
    print('wrote %d of %d' % (done, len(payload)))
    for k, e in bad:
        print('   FAILED %s %s' % (k, e))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
