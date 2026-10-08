# -*- coding: utf-8 -*-
"""Give each plus-size / length tile a real destination variant.

Halara maps 1X, 2X and 3X to the SAME plus-size product (mappingSpus), so three tiles share one
handle. That is faithful, but ours all landed on the sibling PDP with nothing chosen, so the three
tiles were indistinguishable once you clicked. Resolve each label to the target product's matching
variant and store `variant_id`; the snippet then links to ?variant=<id> and the sibling opens on
the size the shopper asked for.

Labels that do not correspond to a size on the target (Capri, Light Warm, ...) are left alone -
those are genuinely "a different product", not "a size of this one".
"""
import json
import halara_common as hc
import upload_shopify_draft as U

s, t = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
sp = U.Shopify(s, t, U.API_VERSION)

LIST_Q = """
query($c: String) {
  products(first: 60, after: $c, query: "handle:hl-*") {
    pageInfo { hasNextPage endCursor }
    edges { node { id handle
      metafields(first: 60, namespace: "custom") { edges { node { key value } } } } }
  }
}
"""
VAR_Q = """
query($q: String!) {
  products(first: 1, query: $q) {
    edges { node { id handle
      variants(first: 100) { nodes { id title selectedOptions { name value } } } } }
  }
}
"""
MSET = """
mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { metafields { key } userErrors { message } }
}
"""

KEYS = ['pdp_plus_size_links', 'pdp_length_links', 'pdp_warmth_links']

cur, rows = None, []
while True:
    r = sp.call(LIST_Q, {'c': cur})['products']
    rows += [e['node'] for e in r['edges']]
    if not r['pageInfo']['hasNextPage']:
        break
    cur = r['pageInfo']['endCursor']
print('products:', len(rows))

cache = {}


def size_variants(handle):
    if handle in cache:
        return cache[handle]
    e = sp.call(VAR_Q, {'q': 'handle:' + handle})['products']['edges']
    out = {}
    if e:
        for v in e[0]['node']['variants']['nodes']:
            sz = next((o['value'] for o in v['selectedOptions'] if o['name'].lower() == 'size'), None)
            if sz and sz not in out:
                out[sz] = int(v['id'].rsplit('/', 1)[-1])
    cache[handle] = out
    return out


patched = resolved = 0
for p in rows:
    mf = {e['node']['key']: e['node']['value'] for e in p['metafields']['edges']}
    payload = []
    for k in KEYS:
        if k not in mf:
            continue
        try:
            rs = json.loads(mf[k])
        except Exception:
            continue
        changed = False
        for row in rs:
            h, lab = row.get('handle'), (row.get('label') or '').strip()
            if not h or not lab or not row.get('exists'):
                continue
            vid = size_variants(h).get(lab)
            if vid and row.get('variant_id') != vid:
                row['variant_id'] = vid
                changed = True
                resolved += 1
        if changed:
            payload.append({'ownerId': p['id'], 'namespace': 'custom', 'key': k,
                            'type': 'json', 'value': json.dumps(rs, ensure_ascii=False)})
    if payload:
        r = sp.call(MSET, {'m': payload})
        ue = r['metafieldsSet']['userErrors']
        if ue:
            print('  ERR', p['handle'][:40], ue[:1])
        else:
            patched += len(payload)

print('metafields updated: %d   tile destinations resolved to a variant: %d' % (patched, resolved))
