# -*- coding: utf-8 -*-
"""The on-image model badge and the size chart's Model Fit must name the SAME model.

They are two surfaces onto one fact. Every product used to ship the hardcoded placeholder
"Model is 5'8" wearing size L" on the image while the chart said, for example, 5'9" wearing S -
a page contradicting itself. Halara's mokaModelSize is the single source for both.

Checks the RENDERED page, not just the metafield, and compares the badge's height/size against
the height/size inside the chart payload actually served to the browser.
"""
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
BADGE = re.compile(r'<span class="bsc-model-note"[^>]*>([^<]*)</span>')
# "Model is 5'9" wearing size S"  /  "Model is 5'9", wearing: S"
PARSE = re.compile(r"Model is\s*(.+?)[,\s]*wearing:?\s*(?:size\s*)?(.+?)\s*$")

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
cur, rows = None, []
while True:
    r = sp.call(B.LIST_Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']
charts = {B.canon(d['_slug']): d for d in B.load_all()}


def check(p):
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    d = charts.get(B.canon(mf.get('pdp_source_slug')))
    mi = next((m for m in ((d or {}).get('mokaModelSize') or [])
               if str(m.get('unit', '')).lower() == 'in'), None)
    url = 'https://celestelamour.com/products/%s%s' % (p['handle'], PREVIEW)
    html = ''
    for a in range(4):
        r = requests.get(url, headers=HDR, timeout=90)
        html = r.text
        if r.status_code == 200 and len(html) > 40000:
            break
        time.sleep(2 * (a + 1))

    issues = []
    badges = set(BADGE.findall(html))
    m = PAYLOAD.search(html)
    cfg = (json.loads(m.group(1)).get('json_metafield') or {}) if m else {}
    model = cfg.get('model_fit') or {}
    title_in = ((model.get('title') or {}) if isinstance(model.get('title'), dict)
                else {'in': model.get('title')}).get('in') or ''

    if not mi:
        if badges:
            issues.append('badge present though Halara names no model: %r' % list(badges)[:1])
        if model:
            issues.append('chart shows a model Halara does not name')
        return p['handle'], issues, 'no model'

    want_badge = "Model is %s wearing size %s" % (mi['height'], mi['wearing'])
    if not badges:
        issues.append('no badge rendered')
    elif len(badges) > 1:
        issues.append('badge text differs between media tiles: %s' % sorted(badges)[:2])
    elif list(badges)[0].strip() != want_badge:
        issues.append('badge %r != %r' % (list(badges)[0][:40], want_badge))

    want_title = 'Model is %s, wearing: %s' % (mi['height'], mi['wearing'])
    if title_in.strip() != want_title:
        issues.append('chart model line %r != %r' % (title_in[:40], want_title))

    det = model.get('details') or {}
    for k in ('bust', 'waist', 'hip'):
        if (det.get(k) or {}).get('in') != mi.get(k):
            issues.append('%s %r != Halara %r' % (k, (det.get(k) or {}).get('in'), mi.get(k)))

    # the two surfaces must agree with each other, not merely each with the source
    bh = PARSE.search(list(badges)[0]) if badges else None
    ch = PARSE.search(title_in)
    if bh and ch and (bh.group(1).strip(), bh.group(2).strip()) != (ch.group(1).strip(), ch.group(2).strip()):
        issues.append('badge and chart disagree: %s vs %s' % (bh.groups(), ch.groups()))
    return p['handle'], issues, '%s / %s' % (mi['height'], mi['wearing'])


with ThreadPoolExecutor(max_workers=3) as ex:
    res = list(ex.map(check, rows))

bad = [r for r in res if r[1]]
print('products checked                         : %d' % len(res))
print('badge and Model Fit name the same model  : %d' % sum(1 for r in res if not r[1]))
print('with problems                            : %d' % len(bad))
from collections import Counter
c = Counter(r[2] for r in res)
print('\nmodel per product (height / size worn):')
for k, v in c.most_common():
    print('   %3dx  %s' % (v, k))
for h, iss, _ in bad[:12]:
    print('   %-56s %s' % (h[:54], '; '.join(iss)[:100]))
sys.exit(0)
