# -*- coding: utf-8 -*-
"""Write descriptionHtml + BOTH seo fields for every hl-* product, idempotently.

Shopify's ProductInput.seo replaces the whole object: sending {title} alone nulls the
description. Always send both.

The seo title deliberately carries NO brand suffix - layout/theme.liquid already appends
" | Celeste L'Amour", and including it produced "... | Celeste | Celeste L'Amour".
"""
import html
import json
import re

import halara_common as hc
import upload_shopify_draft as U
from bsc_meta import debrand

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)
SRC = json.load(open('_bsc_halara.json', encoding='utf-8'))
LOW = {k.lower(): k for k in SRC}

Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle title descriptionHtml seo { title description }
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } }
  }
}
"""
UPD = """
mutation($i: ProductInput!) {
  productUpdate(input: $i) { product { handle } userErrors { field message } }
}
"""


def esc(x):
    return html.escape(str(x or '').strip())


def strip_brand(x):
    return re.sub(r"\s*\|\s*Celeste(\s+L['’]Amour)?\s*$", '', x or '').strip()


cur, rows = None, []
while True:
    r = sp.call(Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']
print('products:', len(rows))

wrote = 0
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    rec = SRC.get(LOW.get((mf.get('pdp_source_slug') or '').lower(), ''), {})
    ext = rec.get('ext') or {}
    title = p['title']

    summary = debrand(ext.get('ai_summary') or '') or debrand(mf.get('pdp_fabric_description') or '')
    fabric_t = debrand(ext.get('fabric_title') or '')
    fabric_d = debrand(ext.get('fabric_description') or '')
    tags = [debrand(x) for x in (ext.get('feature_tags') or [])][:8]
    mats = (mf.get('pdp_materials_text') or '').strip()
    care = (mf.get('pdp_care_text') or '').strip()

    parts = []
    if summary:
        parts.append('<p>%s</p>' % esc(summary))
    if fabric_t or fabric_d:
        parts.append('<h3>%s</h3><p>%s</p>' % (esc(fabric_t or 'Fabric'), esc(fabric_d)))
    if tags:
        parts.append('<h3>Fit &amp; Features</h3><ul>%s</ul>'
                     % ''.join('<li>%s</li>' % esc(x) for x in tags))
    if mats:
        parts.append('<h3>Materials</h3><p>%s</p>' % esc(mats))
    if care:
        items = [l for l in care.splitlines() if l.strip()][:8]
        parts.append('<h3>Care</h3><ul>%s</ul>' % ''.join('<li>%s</li>' % esc(x) for x in items))
    body = ''.join(parts) or "<p>%s from Celeste L'Amour.</p>" % esc(title)

    seo_title = strip_brand(title)[:70]
    seo_desc = re.sub(r'\s+', ' ', summary or ("%s from Celeste L'Amour." % title)).strip()
    if len(seo_desc) > 155:
        seo_desc = seo_desc[:152].rsplit(' ', 1)[0] + '...'

    r = sp.call(UPD, {'i': {'id': p['id'], 'descriptionHtml': body,
                            'seo': {'title': seo_title, 'description': seo_desc}}})
    ue = r['productUpdate']['userErrors']
    if ue:
        print('  ERR', p['handle'][:44], ue[:1])
    else:
        wrote += 1
print('written: %d/%d' % (wrote, len(rows)))

cur, bad = None, {'title': 0, 'desc': 0, 'body': 0, 'dupbrand': 0}
while True:
    r = sp.call(Q, {'c': cur})['products']
    for e in r['edges']:
        n = e['node']
        if not (n['seo']['title'] or '').strip():
            bad['title'] += 1
        if not (n['seo']['description'] or '').strip():
            bad['desc'] += 1
        if not (n['descriptionHtml'] or '').strip():
            bad['body'] += 1
        if 'Celeste' in (n['seo']['title'] or ''):
            bad['dupbrand'] += 1
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']
print('VERIFY  empty seo.title=%d  empty seo.description=%d  empty description=%d  brand-in-seo-title=%d'
      % (bad['title'], bad['desc'], bad['body'], bad['dupbrand']))
