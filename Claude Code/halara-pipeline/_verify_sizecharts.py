# -*- coding: utf-8 -*-
"""Every PDP must ship Halara's own size chart, and the selected-size strip must be on the page.

Reads the rendered HTML rather than the metafield, so it proves what a shopper actually receives:
the theme embeds the chart as JSON in <script id="PdpSizeChartData-...">, which is exactly what
assets/pdp-size-chart-v2.js renders the modal from.
"""
import glob
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import bsc_sizechart as B
import halara_common as hc
import upload_shopify_draft as U

HDR = {'User-Agent': 'Mozilla/5.0'}
PREVIEW = '?preview_theme_id=146001920051'
PAYLOAD = re.compile(
    r'<script type="application/json" id="PdpSizeChartData-[^"]+">\s*(\{.*?\})\s*</script>', re.S)

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { handle
      metafields(first: 80, namespace: "custom") { edges { node { key value } } } } } }
}
"""
cur, rows = None, []
while True:
    r = sp.call(Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']

charts = {B.canon(d['_slug']): d for d in B.load_all()}


def check(p):
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    want = B.build_payload(charts[B.canon(mf.get('pdp_source_slug'))])
    url = 'https://celestelamour.com/products/%s%s' % (p['handle'], PREVIEW)
    html, status = '', 0
    for a in range(4):
        r = requests.get(url, headers=HDR, timeout=90)
        status, html = r.status_code, r.text
        if status == 200 and len(html) > 40000:
            break
        time.sleep(2 * (a + 1))

    issues = []
    m = PAYLOAD.search(html)
    if not m:
        issues.append('no size-chart payload in HTML')
    else:
        try:
            got = (json.loads(m.group(1)) or {}).get('json_metafield')
        except Exception as e:
            got = None
            issues.append('payload JSON invalid: %s' % str(e)[:40])
        if not got:
            issues.append('json_metafield is null (would fall back to the hardcoded XS-XL table)')
        else:
            for key in ('body_measurements', 'product_measurements'):
                if json.dumps(got.get(key), sort_keys=True) != json.dumps(want.get(key), sort_keys=True):
                    issues.append('%s does not match Halara' % key)
            for key in ('body_note', 'product_note'):
                if (got.get(key) or '') != (want.get(key) or ''):
                    issues.append('%s caption differs' % key)
            if [c.get('code') for c in got.get('countries') or []] != \
               [c.get('code') for c in want.get('countries') or []]:
                issues.append('size-system list differs')
            # The group toggle is required on the 21 products where Halara has one and must be
            # absent on the rest - the earlier rule assumed it was always a deviation, which is
            # how 21 products shipped with a single group's numbers and no way to see the others.
            if json.dumps(got.get('lengths'), sort_keys=True) != json.dumps(want.get('lengths'), sort_keys=True):
                issues.append('size-group toggle differs from Halara (%s vs %s)'
                              % ([l.get('code') for l in got.get('lengths') or []],
                                 [l.get('code') for l in want.get('lengths') or []]))
            if (got.get('default_length') or '') != (want.get('default_length') or ''):
                issues.append('default group differs')
            if 'size_worn' in json.dumps(got):
                issues.append('carries size_worn, which Halara does not show')
            mw, mg = want.get('model_fit') or {}, got.get('model_fit') or {}
            if bool(mw) != bool(mg):
                issues.append('model fit presence differs')
            elif mw and not isinstance(mg.get('title'), dict):
                issues.append('model title is not unit-keyed')
            hw, hg = want.get('how_to_measure') or {}, got.get('how_to_measure') or {}
            if json.dumps(hw, sort_keys=True) != json.dumps(hg, sort_keys=True):
                issues.append('how_to_measure differs')

    if 'bsc-size-measure' not in html:
        issues.append('selected-size measurement strip missing')
    if 'data-bsc-measure-body' not in html or 'data-bsc-measure-product' not in html:
        issues.append('measurement strip rows missing')
    if 'Liquid error' in html:
        issues.append('LIQUID ERROR on page')
    ngroups = len((want.get('lengths') or []))
    return p['handle'], status, len(html), issues, ngroups


with ThreadPoolExecutor(max_workers=3) as ex:
    res = list(ex.map(check, rows))

bad = [r for r in res if r[3]]
print('products checked                  : %d' % len(res))
print('non-200 / short responses         : %d' % sum(1 for r in res if r[1] != 200 or r[2] < 40000))
print('serving Halara\'s own size chart   : %d' % sum(1 for r in res if not r[3]))
multi = sum(1 for r in res if r[4] > 1)
print('with a multi-group toggle (Halara: 21) : %d' % multi)
print('with problems                     : %d' % len(bad))
for h, st, sz, iss, ng in bad[:15]:
    print('   %-58s %s' % (h[:56], '; '.join(iss)[:90]))
sys.exit(0)
