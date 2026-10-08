# -*- coding: utf-8 -*-
"""
Bring the cross-sell card's type tokens to the bag's, on a STAGING theme.

These five live in the TEMPLATE, not the section CSS, so changing the stylesheet alone would
be overridden by the merchant's own saved values. Measured on the live bag 2026-10-06:

    card_title_font_size   14 -> 12      h4.hl-cyf__title
    card_price_font_size   15 -> 12      .hl-cyf__price
    card_promo_font_size   14 -> 10.5    .hl-cyf__price-discount  (needs the step 0.5 schema)
    sale_price_color  #121212 -> #666666 .hl-cyf__price-final
    compare_at_price_color
                      #333333 -> #666666 .hl-cyf__price s

card_text_color is deliberately LEFT at #121212: the bag's title is rgb(12,10,9), a difference
no one can see, and --pdp-cross-text-color also paints the tabs, the heading and the arrows.

Refuses any theme whose role is not `unpublished`.
Order matters: push the SECTION first and let its schema compile, or Shopify silently drops
the settings it does not yet recognise - which is how cart.json lost 5 settings on 2026-10-05.

    python patch_template.py 146180571187
    python patch_template.py 146180571187 --check
"""
import io, json, sys, time, urllib.request, urllib.parse

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TEMPLATES = ['templates/product.buy-2-get-1-free.json', 'templates/product.tc-pack.json']
SECTION_TYPE = 'pdp-cross-sell-tabs'
CHANGES = {
    'card_title_font_size': 12,
    'card_price_font_size': 12,
    'card_promo_font_size': 10.5,
    'sale_price_color': '#666666',
    'compare_at_price_color': '#666666',
    # The +N counter sat flush on the card edge at 1440 and ONE PIXEL PAST it at 390.
    # Cause: the swatch row is overflow-x:auto and was overflowing (195 against 186 of
    # room desktop, 164 against 154 mobile), and a scroll container's padding-right is
    # not honoured at the inline end - so the 8px gutter silently vanished.
    # 5 dots + counter never fit. At 4 / 3 the row stops overflowing, which restores the
    # gutter instead of papering over it:
    #   desktop 4*24 + 4*7 + 24 + 16 = 164 <= 186
    #   mobile  3*24 + 3*7 + 24 + 16 = 133 <= 154
    'swatch_limit': 4,
    'swatch_limit_mobile': 3,
}

env = {}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env', encoding='utf-8'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1)
        env[k.strip()] = v.strip()
SHOP, TOKEN = env['SHOPIFY_SHOP'], env['SHOPIFY_ADMIN_TOKEN']
API = 'https://%s/admin/api/2024-10' % SHOP


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={'X-Shopify-Access-Token': TOKEN,
                                        'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r))


def get(tid, key):
    return call('GET', '%s/themes/%s/assets.json?asset[key]=%s'
                % (API, tid, urllib.parse.quote(key)))['asset']['value']


tid = sys.argv[1]
check_only = '--check' in sys.argv

t = {str(x['id']): x for x in call('GET', '%s/themes.json' % API)['themes']}.get(str(tid))
if not t:
    sys.exit('theme %s not found' % tid)
print('target: %s  role=%s  %s' % (t['id'], t['role'], t['name']))
if t['role'] != 'unpublished':
    sys.exit('REFUSED: role is %r, not "unpublished".' % t['role'])

failed = False
for key in TEMPLATES:
    doc = json.loads(get(tid, key))
    sids = [s for s, v in doc.get('sections', {}).items() if v.get('type') == SECTION_TYPE]
    if not sids:
        print('  %-46s no %s section, skipped' % (key, SECTION_TYPE))
        continue
    existing = doc['sections'][sids[0]].get('settings', {})
    before = len(existing)
    # Some keys are NEW (swatch_limit_mobile was never set - the Liquid fell back to its
    # `| default: 4`). The read-back guard must expect those, or adding one looks like
    # Shopify silently dropping settings, which is the failure this check exists to catch.
    added = [k for k in CHANGES if k not in existing]
    expect = before + len(added)
    for sid in sids:
        doc['sections'][sid].setdefault('settings', {}).update(CHANGES)

    if not check_only:
        call('PUT', '%s/themes/%s/assets.json' % (API, tid),
             {'asset': {'key': key, 'value': json.dumps(doc, indent=2, ensure_ascii=False)}})
        time.sleep(1.5)

    back = json.loads(get(tid, key))
    st = back['sections'][sids[0]].get('settings', {})
    after = len(st)
    bad = {k: (v, st.get(k)) for k, v in CHANGES.items() if st.get(k) != v}
    ok = (after == expect) and not bad
    print('  %-46s settings %d -> %d (expect %d, new: %s)  %s'
          % (key, before, after, expect, ','.join(added) or '-', 'OK' if ok else '*** FAILED ***'))
    if bad:
        for k, (want, got) in bad.items():
            print('      %-26s want=%-9r got=%r' % (k, want, got))
    if not ok:
        failed = True

sys.exit(1 if failed else 0)
