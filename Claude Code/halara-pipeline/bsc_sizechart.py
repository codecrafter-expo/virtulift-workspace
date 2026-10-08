# -*- coding: utf-8 -*-
"""Halara's per-product size chart, pulled from the endpoint their own PDP calls.

Every one of the 60 clones currently shows the theme's generic XS-XL fallback chart, because
none of the custom.pdp_size_chart_* metafields were ever populated. On a plus-size capri that
means the page claimed XS-XL with a 28in inseam where Halara states 1X-3X with 21in - wrong
sizes and wrong numbers on every product page.

The chart is NOT in __NEXT_DATA__; the PDP fetches it after load. Endpoint found by listing
performance.getEntriesByType('resource') on a live PDP:

    GET https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart
        ?productId=<reqGoodsBasicInfo.id>&hash=<ms>&timestamp=<ms>

`hash` is just the millisecond timestamp - no signing. The bodyInseam/productInseam query params
the PDP sends are a no-op: verified by diffing the payload with and without them (identical).

Response (data.data):
    bodySizeSort   column order, e.g. [Size, US SIZE, UK SIZE, ..., Waist, Hip]
    bodySize       one row per size PER UNIT - unit "CM" and unit "IN" both present
    productSort    e.g. [Size, Inseam, Outseam]
    productSize    same doubling by unit
    mokaModelSize  model fit, one entry per unit, + mokaTip lines
    bodySizeTip / productSizeTip   the captions under each table
    modelImgUrl / outseamImgUrl + *ImgTips   the How To Measure art

  python bsc_sizechart.py fetch     # pull all 60 -> sizechart_cache/<productId>.json
  python bsc_sizechart.py report    # summarise structural variation across the 60
"""
from __future__ import annotations

import glob
import io
import json
import os
import pathlib
import re
import sys
import time
from urllib.parse import quote

import halara_next as hn

CACHE = pathlib.Path('sizechart_cache')
API = 'https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart'


def product_ids():
    """{source slug: numeric Halara product id} from the cached PDPs."""
    out = {}
    for f in sorted(glob.glob('halara_cache/*.html')):
        slug = os.path.basename(f)[:-5]
        props = hn.parse_props(io.open(f, 'rb').read().decode('utf-8', 'replace')) or {}
        pid = ((props.get('reqGoodsBasicInfo') or {}).get('id') or '').strip()
        if pid:
            out[slug] = pid
        else:
            print('   no product id for %s' % slug[:60])
    return out


def slug(name):
    """Bucket key / option code. normalizeCode() in the theme is trim + whitespace->underscore and
    the result is lowercased at every comparison, so emit that form directly and the two agree."""
    return re.sub(r'\s+', '_', (name or '').strip()).lower() or 'default'


def call_chart(sess, pid, group=None):
    ts = int(time.time() * 1000)
    url = '%s?productId=%s' % (API, pid)
    if group:
        q = quote(group, safe='')
        url += '&bodyInseam=%s&productInseam=%s' % (q, q)
    url += '&hash=%d&timestamp=%d' % (ts, ts)
    j = sess.get(url, timeout=60).json()
    return (j.get('data') or {}).get('data')


def fetch_all(force=False):
    """Pull every size group, not just the one the endpoint returns by default.

    Halara's modal puts a group toggle above BOTH tables on 21 of the 60 products - "7/8 Length /
    Full Length", or "Regular / Petite / Tall / Extra Tall / Ultra Tall" - and the garment numbers
    really do differ per group (163228: 7/8 is inseam 25, Full Length is 27). The response only
    ever carries the CURRENTLY CHOSEN group's rows; the bodyInseam/productInseam query params pick
    which. They look like a no-op if you only test a single-group product, which is how an earlier
    version of this file came to claim they were one and cached 21 products half-empty.
    """
    CACHE.mkdir(exist_ok=True)
    s = hn.session()
    ids = product_ids()
    print('product ids resolved: %d' % len(ids))
    ok = skipped = failed = calls = 0
    for slug_, pid in sorted(ids.items()):
        dest = CACHE / ('%s.json' % pid)
        if dest.exists() and not force:
            skipped += 1
            continue
        try:
            base = call_chart(s, pid)
            calls += 1
            if not base:
                failed += 1
                print('   FAILED %-8s empty payload' % pid)
                continue
            groups = [g for g in (base.get('sizeGroup') or []) if (g.get('groupName') or '').strip()]
            collected = []
            if len(groups) <= 1:
                g = groups[0] if groups else {}
                collected.append({'name': g.get('groupName') or '',
                                  'label': g.get('groupNameTranslate') or g.get('groupName') or '',
                                  'code': slug(g.get('groupName')),
                                  'current': True,
                                  'bodySize': base.get('bodySize') or [],
                                  'productSize': base.get('productSize') or []})
            else:
                for g in groups:
                    time.sleep(0.35)
                    d = call_chart(s, pid, g['groupName'])
                    calls += 1
                    if not d:
                        print('   group FAILED %-8s %s' % (pid, g['groupName']))
                        continue
                    collected.append({'name': g['groupName'],
                                      'label': g.get('groupNameTranslate') or g['groupName'],
                                      'code': slug(g['groupName']),
                                      'current': bool(g.get('currentChoose')),
                                      'bodySize': d.get('bodySize') or [],
                                      'productSize': d.get('productSize') or []})
            base['_slug'] = slug_
            base['_productId'] = pid
            base['_groups'] = collected
            io.open(dest, 'w', encoding='utf-8').write(json.dumps(base, ensure_ascii=False, indent=1))
            ok += 1
        except Exception as e:
            failed += 1
            print('   ERROR  %-8s %s' % (pid, str(e)[:70]))
        time.sleep(0.35)
    print('fetched %d, already cached %d, failed %d (%d API calls)' % (ok, skipped, failed, calls))


def load_all():
    out = []
    for f in sorted(glob.glob(str(CACHE / '*.json'))):
        out.append(json.loads(io.open(f, encoding='utf-8').read()))
    return out


def report():
    rows = load_all()
    print('size charts cached: %d\n' % len(rows))
    from collections import Counter
    bs, ps, units, gtype, tips = Counter(), Counter(), Counter(), Counter(), Counter()
    nomodel = noprod = nobody = 0
    for d in rows:
        bs[tuple(d.get('bodySizeSort') or [])] += 1
        ps[tuple(d.get('productSort') or [])] += 1
        gtype[d.get('sizeGuideType')] += 1
        for r in (d.get('bodySize') or []):
            units[str(r.get('unit')).upper()] += 1
        tips[(d.get('bodySizeTip') or '')[:60]] += 1
        if not (d.get('mokaModelSize') or []):
            nomodel += 1
        if not (d.get('productSize') or []):
            noprod += 1
        if not (d.get('bodySize') or []):
            nobody += 1
    print('body table column sets (%d distinct):' % len(bs))
    for k, v in bs.most_common():
        print('   %2dx  %s' % (v, ' | '.join(k)))
    print('\nproduct table column sets (%d distinct):' % len(ps))
    for k, v in ps.most_common():
        print('   %2dx  %s' % (v, ' | '.join(k)))
    print('\nunits seen        :', dict(units))
    print('sizeGuideType     :', dict(gtype))
    print('charts with NO body table    :', nobody)
    print('charts with NO product table :', noprod)
    print('charts with NO model fit     :', nomodel)
    print('\nbody captions (%d distinct):' % len(tips))
    for k, v in tips.most_common(4):
        print('   %2dx  %s' % (v, k))


# --------------------------------------------------------------- map -> theme payload
# assets/pdp-size-chart-v2.js reads one JSON blob (custom.pdp_size_chart_data) and already
# supports everything Halara shows: a size-system dropdown (countries), an IN/CM toggle, both
# tables with their captions, a model-fit card and a how-to-measure block. It was simply never
# given data, so all 60 fell through to the hardcoded XS-XL table at the top of that file.
# getMeasurement() falls back to row.measurements.default, so no length axis is needed.

def country_columns(d):
    """[{label, code, key}] for the size systems Halara actually offers in its dropdown.

    bodySizeSort lists ELEVEN columns including "MX SIZE", but goodsSizeTypeList - which is what
    drives Halara's dropdown - names only seven and omits MX. Offering MX would be a deviation,
    so goodsSizeTypeList wins and bodySizeSort is only the fallback ordering.
    """
    codes = [c.strip().upper() for c in (d.get('goodsSizeTypeList') or []) if c and c.strip()]
    if not codes:
        for col in (d.get('bodySizeSort') or []):
            c = (col or '').strip()
            if c.upper().endswith('SIZE') and c != 'Size':
                codes.append(c.split()[0].upper())
    return [{'label': '%s SIZE' % c, 'code': c, 'key': c.lower() + 'Size'} for c in codes]


def _by_unit(rows):
    a, b = {}, {}
    for r in rows or []:
        (a if str(r.get('unit', '')).upper() == 'IN' else b)[r.get('size')] = r
    return a, b


def build_payload(d):
    cols = country_columns(d)
    groups = d.get('_groups') or []
    if not groups:
        groups = [{'name': '', 'label': '', 'code': 'default', 'current': True,
                   'bodySize': d.get('bodySize') or [], 'productSize': d.get('productSize') or []}]
    cur = next((g for g in groups if g.get('current')), groups[0])

    def pair(a, b, k):
        return {'in': (a or {}).get(k) or '', 'cm': (b or {}).get(k) or ''}

    # Size order follows the group Halara opens on, then any size only later groups carry
    # (202620's Regular table has XXS where Extra Petite does not).
    order, seen = [], set()
    for g in [cur] + [x for x in groups if x is not cur]:
        for r in g['bodySize']:
            sz = r.get('size')
            if sz and sz not in seen:
                seen.add(sz)
                order.append(sz)

    body_by_size, prod_by_size, country_by_size = {}, {}, {}
    for g in groups:
        bin_, bcm = _by_unit(g['bodySize'])
        pin, pcm = _by_unit(g['productSize'])
        for sz in set(list(bin_) + list(bcm)):
            ri, rc = bin_.get(sz) or {}, bcm.get(sz) or {}
            body_by_size.setdefault(sz, {})[g['code']] = {'waist': pair(ri, rc, 'waist'),
                                                          'hip': pair(ri, rc, 'hip')}
            if sz not in country_by_size or g is cur:
                country_by_size[sz] = {c['code']: (ri.get(c['key']) or rc.get(c['key']) or '')
                                       for c in cols}
        for sz in set(list(pin) + list(pcm)):
            ri, rc = pin.get(sz) or {}, pcm.get(sz) or {}
            prod_by_size.setdefault(sz, {})[g['code']] = {'inseam': pair(ri, rc, 'inseam'),
                                                          'outseam': pair(ri, rc, 'outseam')}

    body = [{'size': sz, 'country_sizes': country_by_size.get(sz, {}),
             'measurements': body_by_size[sz]} for sz in order if sz in body_by_size]
    product = [{'size': sz, 'measurements': prod_by_size[sz]} for sz in order if sz in prod_by_size]

    moka = {str(m.get('unit', '')).lower(): m for m in (d.get('mokaModelSize') or [])}
    mi, mc = moka.get('in') or {}, moka.get('cm') or {}
    tips = d.get('mokaTip') or []
    tip_cm = next((t for t in tips if 'cm' in t.lower()), '')
    tip_in = next((t for t in tips if t != tip_cm), '')
    model = {}
    if mi or mc:
        model = {'image': mi.get('mokaImgUrl') or mc.get('mokaImgUrl') or '',
                 'image_alt': 'Model fit',
                 'title': {'in': tip_in, 'cm': tip_cm},
                 # no size_worn: Halara's card is the title line then Bust/Waist/Hip only, and the
                 # size worn is already stated in the title ("... wearing: 1X")
                 'details': {'bust': pair(mi, mc, 'bust'),
                             'waist': pair(mi, mc, 'waist'),
                             'hip': pair(mi, mc, 'hip')}}

    def tiplist(v):
        return [{'title': t.get('title') or '', 'copy': t.get('content') or ''} for t in (v or [])]

    return {
        'title': d.get('title') or 'Size Chart',
        'countries': [{'label': c['label'], 'code': c['code']} for c in cols],
        'lengths': [{'label': g['label'], 'code': g['code']} for g in groups],
        'default_country': 'US', 'default_unit': 'in', 'default_length': cur['code'],
        'body_title': 'Body Measurements', 'body_note': d.get('bodySizeTip') or '',
        'product_title': 'Product Measurements', 'product_note': d.get('productSizeTip') or '',
        'body_measurements': body, 'product_measurements': product,
        'model_fit': model,
        'how_to_measure': {'body_image': d.get('modelImgUrl') or '',
                           'product_image': d.get('outseamImgUrl') or '',
                           'body_tips': tiplist(d.get('modelImgTips')),
                           'product_tips': tiplist(d.get('outseamImgTips'))},
    }


# --------------------------------------------------------------- write to Shopify
import re
import unicodedata


def canon(s):
    if not s:
        return ''
    s = unicodedata.normalize('NFKC', s).strip().lower()
    s = s.replace('\u2122', '').replace('\u00ae', '')
    return re.sub(r'tm', '', re.sub(r'[^a-z0-9]', '', s))


LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle
      metafields(first: 80, namespace: "custom") { edges { node { key value } } } } } }
}
"""
SET_M = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { userErrors { field message } }
}
"""


def write_all(apply=False):
    import halara_common as hc
    import upload_shopify_draft as U
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)
    cur, rows = None, []
    while True:
        r = sp.call(LIST_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']

    charts = {canon(d['_slug']): d for d in load_all()}
    payload, done, missing, biggest = [], 0, [], 0
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        d = charts.get(canon(mf.get('pdp_source_slug')))
        if not d:
            missing.append(p['handle'])
            continue
        blob = json.dumps(build_payload(d), ensure_ascii=False)
        biggest = max(biggest, len(blob))
        if (mf.get('pdp_size_chart_data') or '') == blob:
            continue
        done += 1
        payload.append({'ownerId': p['id'], 'namespace': 'custom',
                        'key': 'pdp_size_chart_data', 'type': 'json', 'value': blob})

    print('products: %d   charts matched: %d   needing a write: %d   largest blob: %d bytes'
          % (len(rows), len(rows) - len(missing), done, biggest))
    for h in missing:
        print('   NO CHART for', h[:70])
    if not apply:
        print('(plan only - pass "apply")')
        return
    for i in range(0, len(payload), 25):
        r = sp.call(SET_M, {'m': payload[i:i + 25]})
        for e in r['metafieldsSet']['userErrors']:
            print('   ERR', e)
    print('wrote pdp_size_chart_data on %d products' % done)


if 'write' in sys.argv:
    write_all(apply='apply' in sys.argv)


# --------------------------------------------------------------- on-image model badge
def model_note(d):
    """The badge text for the bottom-right of the product image frame.

    Halara has no such badge - it is our own addition - but its numbers must be the SAME model
    Halara names in the size chart's Model Fit, or the page contradicts itself: every product was
    shipping the hardcoded placeholder "Model is 5'8\" wearing size L" while the chart said, for
    instance, 5'9" wearing S. Model height and size worn vary per product (5'6"-5'10", S/1X/XL).

    Returns '' when Halara names no model, so the snippet renders no badge at all.
    """
    mi = next((m for m in (d.get('mokaModelSize') or [])
               if str(m.get('unit', '')).lower() == 'in'), None)
    if not mi:
        return ''
    h, w = (mi.get('height') or '').strip(), (mi.get('wearing') or '').strip()
    if not h or not w:
        return ''
    return 'Model is %s wearing size %s' % (h, w)


def write_model_notes(apply=False):
    import halara_common as hc
    import upload_shopify_draft as U
    s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
    sp = U.Shopify(s, t, U.API_VERSION)
    cur, rows = None, []
    while True:
        r = sp.call(LIST_Q, {'c': cur})['products']
        rows += [e['node'] for e in r['edges']]
        if not r['pageInfo']['hasNextPage']:
            break
        cur = r['pageInfo']['endCursor']

    charts = {canon(d['_slug']): d for d in load_all()}
    payload, changed, blank = [], 0, 0
    for p in rows:
        mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
        d = charts.get(canon(mf.get('pdp_source_slug')))
        if not d:
            print('   NO CHART for', p['handle'][:66])
            continue
        want = model_note(d)
        if not want:
            blank += 1
        have = (mf.get('pdp_model_note') or '').strip()
        if have == want:
            continue
        changed += 1
        print('   %-52s %-34s -> %s' % (p['handle'][:50], have[:32] or '(empty)', want or '(blank)'))
        if not want:
            # Shopify rejects an empty value, and metafieldsSet is all-or-nothing per call - one
            # blank entry silently discards every other write in its batch. Products with no model
            # get the metafield DELETED instead, which is what makes the badge disappear.
            continue
        payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': 'pdp_model_note',
                        'type': 'single_line_text_field', 'value': want})

    print('\nproducts needing a new badge: %d   (no model named by Halara: %d)' % (changed, blank))
    if not apply:
        print('(plan only - pass "apply")')
        return
    wrote = 0
    for i in range(0, len(payload), 25):
        batch = payload[i:i + 25]
        r = sp.call(SET_M, {'m': batch})
        errs = r['metafieldsSet']['userErrors']
        for e in errs:
            print('   ERR', e)
        # report what actually landed, not what was planned
        wrote += 0 if errs else len(batch)
    print('wrote pdp_model_note on %d of %d attempted' % (wrote, len(payload)))


if 'modelnote' in sys.argv:
    write_model_notes(apply='apply' in sys.argv)
