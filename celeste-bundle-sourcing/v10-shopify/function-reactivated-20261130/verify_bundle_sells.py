"""Can the V10 page actually sell a bundle again?

The page's own guard (assets/clx-v10-cart.js) adds the lines, re-reads the cart,
and REMOVES them with "The bundle price or free pairs could not be confirmed."
unless its own lines sum to the tier price with n genuinely free rows. So the
absence of that message, plus the drawer opening, is the guard agreeing with
Shopify - and the cart figures below are the proof underneath it.

Runs against the myshopify origin: celestelamour.com answers /cart.js with
Cloudflare's 429 for the CelesteQAbot label, the myshopify origin answers 200.
POST /cart/clear.js is gated on both, so nothing is cleared - each tier is
measured by its own bundle id, which is how the page measures it too.

usage: python verify_bundle_sells.py [tier ...]   (default: 1 2 3)
"""
import datetime
import json
import sys
from pathlib import Path

import celeste_qa_ua  # noqa: F401  CelesteQAbot, so this is not counted as a shopper
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ORIGIN = 'https://5k20rb-1r.myshopify.com'
PATH = '/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')
TOTALS = {1: 6495, 2: 9995, 3: 12995}
READ = "async () => (await fetch('/cart.js', {headers:{Accept:'application/json'}})).json()"
tiers = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3]


def run_tier(page, tier):
    total = TOTALS[tier]
    # The myshopify origin is slow and sometimes stalls; a reload is cheaper than
    # a failed run, and the bot cart it leaves behind is harmless because each
    # tier is measured by the bundle id this attempt created.
    for attempt in range(3):
        try:
            page.goto(ORIGIN + PATH, wait_until='domcontentloaded', timeout=120000)
            page.wait_for_selector('[data-clx-atc]', timeout=60000)
            break
        except Exception:
            if attempt == 2:
                raise
    page.wait_for_timeout(1500)
    for selector in ['#shopify-pc__banner__btn-decline:visible',
                     '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
        page.add_locator_handler(page.locator(selector).first,
                                 lambda loc: loc.evaluate('(e)=>e.click()'))
    page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="%d"])' % tier).click()
    page.locator('[data-v10-preset]').last.click()
    for position, value in [('2', '7/8 Length'), ('3', 'M')]:
        page.locator('.clx-v10 .pdp-option-selector[data-option-position="%s"]'
                     '[data-option-value="%s"]:visible' % (position, value)).first.click()
    before = page.evaluate(READ)
    known = {(i.get('properties') or {}).get('_clx_v10_bundle') for i in before['items']}
    row = {'tier': tier, 'expectedCents': total, 'origin': ORIGIN,
           'buttonPrice': page.locator('[data-clx-atc]:visible .clx-atc-price b').first.inner_text(),
           'buttonText': page.locator('[data-clx-atc]:visible').first.inner_text().replace('\n', ' '),
           'cartLinesBefore': len(before['items'])}
    page.locator('[data-clx-atc]:visible').first.click()
    page.wait_for_timeout(9000)
    row['pageMessage'] = (page.locator('[data-v10-cart-message]').first.inner_text()
                          if page.locator('[data-v10-cart-message]').count() else None)
    row['freeRows'] = page.locator('.sb-line__now--free').count()
    row['badges'] = page.locator('[data-sb-lines] .sb-line__tag').all_text_contents()
    cart = page.evaluate(READ)
    groups = {}
    for item in cart['items']:
        gid = (item.get('properties') or {}).get('_clx_v10_bundle')
        if gid and gid not in known:
            groups.setdefault(gid, []).append(item)
    assert len(groups) == 1, {'newGroups': {g: len(v) for g, v in groups.items()},
                              'message': row['pageMessage'], 'row': row}
    mine = sorted(next(iter(groups.values())),
                  key=lambda i: int((i.get('properties') or {})['_clx_v10_slot']))
    row['linePrices'] = [i['final_line_price'] for i in mine]
    row['bundleCents'] = sum(row['linePrices'])
    row['bundleLines'] = len(mine)
    assert row['buttonPrice'] == '$%.2f' % (total / 100.0), row
    assert row['pageMessage'] in (None, '', 'Your %d-pair bundle has been added to your bag.'
                                  % (tier * 2)), row
    assert row['bundleLines'] == tier * 2 and row['bundleCents'] == total, row
    assert row['linePrices'][1::2] == [0] * tier, row
    assert row['badges'][:tier] == ['BUY %d, GET %d FREE' % (tier, tier)] * tier, row
    return row


result = {'origin': ORIGIN, 'botLabel': 'CelesteQAbot', 'orderPlaced': False, 'tiers': []}
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    ctx = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                              has_touch=True, is_mobile=True, service_workers='block')
    page = ctx.new_page()
    page.set_default_timeout(45000)
    try:
        page.goto(ORIGIN + PATH, wait_until='domcontentloaded', timeout=90000)
        theme = page.evaluate('window.Shopify.theme')
        assert str(theme['id']) == '146022301747' and theme['role'] == 'main', theme
        result['theme'] = theme
        print('live theme %s role=%s' % (theme['id'], theme['role']), flush=True)
        for tier in tiers:
            row = run_tier(page, tier)
            result['tiers'].append(row)
            print(json.dumps(row), flush=True)
        result['passed'] = True
    finally:
        (ROOT / ('bundle-sells-%s.json' % stamp)).write_text(
            json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
        browser.close()
print('PASS: the page sells every tier again', flush=True)
