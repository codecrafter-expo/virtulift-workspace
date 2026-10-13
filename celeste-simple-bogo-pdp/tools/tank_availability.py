"""Make every Sculpt Twist Crop Tank variant sellable, and record its swatch colours.

WHY. The bag's "Match your leggings" card offers the tank, and every one of its
99 variants was unsellable: inventory at or below zero with inventoryPolicy DENY,
so Shopify refused the add with "is already sold out". The card worked; there was
simply nothing to add.

WHAT IT CHANGES. inventoryPolicy DENY -> CONTINUE on all 99 variants. It does NOT
invent inventory numbers: the quantities stay exactly as they are and tracking
stays on, so the counts remain truthful. CONTINUE is this catalogue's own
convention - 59 of 60 active products and 236 of 240 variants already use it, and
the legging this page sells is one of them. The tank was the lone outlier.

IT ALSO WRITES custom.pdp_swatch_hex_map on the tank, sampled from the tank's own
variant photographs rather than typed in, because the bag needs to pick the
closest tank colour to the legging the shopper chose and only 13 of the legging's
29 colours exist on the tank by name.

WHY --untrack EXISTS. Setting CONTINUE did not stick: something put all 99
variants back to DENY within an hour, and Shopify's product event log does not
record it, so which app did it cannot be proved from here. Shopify also has no
API to revoke an installed app's scopes - they are granted at install and only
change by uninstalling - so the permission itself cannot be taken away from
code. --untrack is the durable answer available to us: with inventoryItem.tracked
false, Shopify stops consulting inventory for these variants at all, so they are
always purchasable no matter what any sync writes to quantity OR to policy. The
cost is that the tank then carries no stock count. For a dropshipped line sitting
at 0 and -1 with overselling wanted anyway, that count was not doing any work.

    python tools/tank_availability.py              # show what would change
    python tools/tank_availability.py --apply      # DENY -> CONTINUE, + swatch hexes
    python tools/tank_availability.py --untrack    # stop tracking inventory (immune to syncs)
    python tools/tank_availability.py --track      # start tracking again
    python tools/tank_availability.py --revert     # put every variant back to DENY
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

TANK_GID = 'gid://shopify/Product/7847446249523'
LEGGING_GID = 'gid://shopify/Product/7990595289139'

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ENV_CANDIDATES = [
    pathlib.Path(os.environ['CELESTE_ENV']) if os.environ.get('CELESTE_ENV') else None,
    ROOT.parent / 'Claude Code' / 'halara-pipeline' / '.env',
    pathlib.Path.home() / 'OneDrive' / 'Desktop' / 'Claude Code' / 'halara-pipeline' / '.env',
]


def env():
    path = next((p for p in ENV_CANDIDATES if p and p.exists()), None)
    out = {}
    if path:
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    for k in ('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN', 'SHOPIFY_API_VERSION'):
        if os.environ.get(k):
            out[k] = os.environ[k]
    if not out.get('SHOPIFY_SHOP') or not out.get('SHOPIFY_ADMIN_TOKEN'):
        raise SystemExit('no Shopify credentials (looked in %s)' % path)
    out.setdefault('SHOPIFY_API_VERSION', '2024-10')
    return out


E = env()


def gql(query, variables=None):
    body = json.dumps({'query': query, 'variables': variables or {}}).encode('utf-8')
    req = urllib.request.Request(
        'https://%s/admin/api/%s/graphql.json' % (E['SHOPIFY_SHOP'], E['SHOPIFY_API_VERSION']),
        data=body,
        headers={
            'X-Shopify-Access-Token': E['SHOPIFY_ADMIN_TOKEN'],
            'Content-Type': 'application/json',
            'User-Agent': 'CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)',
        },
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                out = json.loads(r.read().decode('utf-8'))
            if out.get('errors'):
                raise SystemExit('GraphQL: ' + json.dumps(out['errors'], indent=1)[:1200])
            return out['data']
        except urllib.error.HTTPError as ex:
            if ex.code == 429 or ex.code >= 500:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit('HTTP %s: %s' % (ex.code, ex.read().decode('utf-8')[:800]))
    raise SystemExit('out of retries')


READ_ITEMS = '''
query($id: ID!) {
  product(id: $id) {
    title
    variants(first: 250) { nodes { inventoryItem { id tracked } } }
  }
}
'''

READ = """
query($id: ID!) {
  product(id: $id) {
    title handle status
    options { name values }
    variants(first: 250) {
      nodes {
        id title availableForSale inventoryQuantity inventoryPolicy
        selectedOptions { name value }
        image { url }
      }
    }
    featuredImage { url }
  }
}
"""

BULK = """
mutation($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    userErrors { field message }
    product { id }
  }
}
"""

SETMF = """
mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    userErrors { field message code }
    metafields { key namespace }
  }
}
"""


def sample_hex(url):
    """Dominant garment colour of one variant photo.

    SAMPLE THE BOTTOM BAND, NOT THE MIDDLE. Every shot in this set is a back
    view: the model's bare back fills the centre of the frame and the garment is
    at the edges, so a centre crop returns a skin tone - the first run of this
    script put #B07050 against all twenty colours, which is how the framing was
    found. The bottom quarter is the matching leggings in the same colourway: a
    large, flat, evenly lit patch, which is the most reliable read in the frame.

    Near-white is backdrop and near-black is shadow, and a narrow skin-tone band
    is dropped as a belt-and-braces guard. Sampled rather than typed so the map
    cannot drift from the photography it describes.
    """
    from PIL import Image
    import colorsys
    import io
    from collections import Counter
    small = url + ('&' if '?' in url else '?') + 'width=300'
    req = urllib.request.Request(small, headers={'User-Agent': 'CelesteQAbot/1.0 (+https://celestelamour.com/robots.txt)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        im = Image.open(io.BytesIO(r.read())).convert('RGB')
    w, h = im.size
    box = im.crop((int(w * 0.20), int(h * 0.78), int(w * 0.80), int(h * 0.97)))
    c = Counter()
    for r_, g_, b_ in box.getdata():
        if r_ > 232 and g_ > 232 and b_ > 232:
            continue
        hue, light, sat = colorsys.rgb_to_hls(r_ / 255, g_ / 255, b_ / 255)
        # skin: warm hue, moderate saturation, mid-to-light. Deep browns and
        # oranges in the catalogue sit outside this band.
        if 0.03 < hue < 0.11 and 0.20 < sat < 0.62 and light > 0.35:
            continue
        c[(r_ // 6 * 6, g_ // 6 * 6, b_ // 6 * 6)] += 1
    if not c:
        return None
    r_, g_, b_ = c.most_common(1)[0][0]
    return '#%02X%02X%02X' % (r_, g_, b_)


TRACK = '''
mutation($id: ID!, $input: InventoryItemInput!) {
  inventoryItemUpdate(id: $id, input: $input) {
    inventoryItem { id tracked }
    userErrors { field message }
  }
}
'''


def set_tracked(flag):
    p = gql(READ_ITEMS, {'id': TANK_GID})['product']
    items = [v['inventoryItem'] for v in p['variants']['nodes'] if v['inventoryItem']['tracked'] != flag]
    print('%s  tracked -> %s on %d variant(s)' % (p['title'], flag, len(items)))
    for i, it in enumerate(items, 1):
        res = gql(TRACK, {'id': it['id'], 'input': {'tracked': flag}})['inventoryItemUpdate']
        if res['userErrors']:
            raise SystemExit('userErrors: ' + json.dumps(res['userErrors'], indent=1))
        if i % 25 == 0:
            print('  ...%d/%d' % (i, len(items)))
    after = gql(READ, {'id': TANK_GID})['product']['variants']['nodes']
    print('done. available now: %d / %d  (tracked=%s)'
          % (sum(1 for v in after if v['availableForSale']), len(after), flag))


def main():
    args = sys.argv[1:]
    if '--untrack' in args or '--track' in args:
        set_tracked('--track' in args)
        return
    hexes_only = '--hexes-only' in args
    apply_ = '--apply' in args or hexes_only
    revert = '--revert' in args
    target = 'DENY' if revert else 'CONTINUE'

    p = gql(READ, {'id': TANK_GID})['product']
    vs = p['variants']['nodes']
    changing = [v for v in vs if v['inventoryPolicy'] != target]

    print('%s  (%s)  %d variants, %d available' % (p['title'], p['handle'], len(vs), sum(1 for v in vs if v['availableForSale'])))
    print('  inventoryPolicy -> %s on %d variant(s)' % (target, len(changing)))
    print('  inventory quantities are NOT touched; tracking stays on')

    if not apply_ and not revert:
        print('\nDRY RUN - nothing written. Re-run with --apply.')
        return

    for i in range(0, 0 if hexes_only else len(changing), 100):
        chunk = [{'id': v['id'], 'inventoryPolicy': target} for v in changing[i:i + 100]]
        res = gql(BULK, {'productId': TANK_GID, 'variants': chunk})['productVariantsBulkUpdate']
        if res['userErrors']:
            raise SystemExit('userErrors: ' + json.dumps(res['userErrors'], indent=1))
        print('  updated %d' % len(chunk))

    if revert:
        print('reverted.')
        return

    # ---- swatch hexes, sampled from the tank's own photography
    colour_opt = next((o for o in p['options'] if o['name'].lower() in ('color', 'colour')), None)
    first_img = {}
    for v in vs:
        c = next((o['value'] for o in v['selectedOptions'] if o['name'].lower() in ('color', 'colour')), None)
        if c and c not in first_img and (v.get('image') or {}).get('url'):
            first_img[c] = v['image']['url']
    hexes = {}
    for c in (colour_opt['values'] if colour_opt else []):
        url = first_img.get(c) or (p.get('featuredImage') or {}).get('url')
        if not url:
            continue
        try:
            h = sample_hex(url)
        except Exception as ex:
            print('  !! %s: %s' % (c, ex))
            continue
        if h:
            hexes[c] = h
            print('  %-18s %s' % (c, h))

    # PREFER THE CURATED HEX WHERE ONE EXISTS. Thirteen of the tank's twenty
    # colour names are also legging colours, and the legging carries a hand-set
    # custom.pdp_swatch_hex_map that is what its own swatches render. Those
    # values win: a photo's bottom band is lit, and sampling read several of the
    # shared colours a stop or two dark (Aura Orange came back #A21218, a deep
    # red, against the curated #E8743B). Sampling is only the source for the
    # seven colours the tank has and the legging does not, where there is no
    # other source at all. Matching the two maps on shared names is also what
    # lets the bag compare them meaningfully.
    curated = gql(
        'query($id: ID!){ product(id:$id){ metafield(namespace:"custom", key:"pdp_swatch_hex_map"){ value } } }',
        {'id': LEGGING_GID},
    )['product']
    curated = json.loads((curated.get('metafield') or {}).get('value') or '{}')
    borrowed = 0
    for c in list(hexes):
        if curated.get(c):
            if curated[c].upper() != hexes[c].upper():
                borrowed += 1
            hexes[c] = curated[c]
    print("  (%d colours taken from the legging curated map instead of the photo)" % borrowed)

    if hexes:
        res = gql(SETMF, {'metafields': [{
            'ownerId': TANK_GID,
            'namespace': 'custom',
            'key': 'pdp_swatch_hex_map',
            'type': 'json',
            'value': json.dumps(hexes),
        }]})['metafieldsSet']
        if res['userErrors']:
            raise SystemExit('metafield userErrors: ' + json.dumps(res['userErrors'], indent=1))
        print('wrote custom.pdp_swatch_hex_map with %d colours' % len(hexes))

    after = gql(READ, {'id': TANK_GID})['product']['variants']['nodes']
    print('\nnow available: %d / %d' % (sum(1 for v in after if v['availableForSale']), len(after)))


if __name__ == '__main__':
    main()
