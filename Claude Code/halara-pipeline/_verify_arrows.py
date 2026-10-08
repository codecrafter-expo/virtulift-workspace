# -*- coding: utf-8 -*-
"""Every navigating tile must carry Halara's arrow; every in-product option tile must not.

Counted off the SVG element, never the class name on its own - the string 'bsc-tile__arrow'
also appears in the stylesheet, which is how an earlier probe fooled itself.
"""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
HDR = {'User-Agent': 'Mozilla/5.0'}
PREVIEW = '?preview_theme_id=146001920051'

Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { handle status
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

KEYS = ['pdp_length_links', 'pdp_warmth_links', 'pdp_plus_size_links']
ARROW = '<svg class="bsc-tile__arrow"'
LINK_TILE = re.compile(r'<a [^>]*class="[^"]*(?:bsc-tile--link|bsc-family__tile)[^"]*"')


def expected(p):
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    n = 0
    for k in KEYS:
        try:
            rs = json.loads(mf.get(k) or 'null') or []
        except Exception:
            continue
        n += sum(1 for x in rs if x.get('exists') and not x.get('current'))
    return n


def check(p):
    """Retry on a short/!200 body - a throttled response counts zero of everything and would
    otherwise read as a missing-tile bug, which is exactly how the first run misreported 4."""
    url = 'https://celestelamour.com/products/%s%s' % (p['handle'], PREVIEW)
    html, status = '', 0
    for attempt in range(4):
        r = requests.get(url, headers=HDR, timeout=90)
        status, html = r.status_code, r.text
        if status == 200 and len(html) > 40000:
            break
        time.sleep(2 * (attempt + 1))
    return p['handle'], expected(p), html.count(ARROW), len(LINK_TILE.findall(html)), status, len(html)


with ThreadPoolExecutor(max_workers=3) as ex:
    res = list(ex.map(check, rows))

tot_exp = tot_arrow = tot_link = 0
bad = []
for h, exp, arrows, links, status, size in res:
    tot_exp += exp
    tot_arrow += arrows
    tot_link += links
    if not (exp == arrows == links):
        bad.append((h, exp, arrows, links, status, size))

print('products checked          : %d' % len(res))
print('link tiles expected       : %d' % tot_exp)
print('<a> link tiles in HTML    : %d' % tot_link)
print('arrow SVGs in HTML        : %d' % tot_arrow)
print('products with a mismatch  : %d' % len(bad))
print('non-200 or short responses: %d' % sum(1 for r in res if r[4] != 200 or r[5] < 40000))
for h, e, a, l, st, sz in bad[:12]:
    print('   %-56s expected %-3d arrows %-3d links %-3d http %s size %d'
          % (h[:54], e, a, l, st, sz))
