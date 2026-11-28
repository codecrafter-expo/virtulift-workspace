"""Prove the LIVE V10 page shows AND charges the new tier prices.

Tier 2 is now $99.95 for four pairs and tier 3 $129.95 for six; tier 1 is
unchanged at $64.95. The page refuses a bundle whose real cart total does not
match its own expectation (assets/clx-v10-cart.js removes the lines and shows a
message), so this checks both halves at once: the figure printed on Add To Cart,
and what Shopify actually puts in the cart.

Adds to a bot cart and clears it again. No order is placed.

Three things this harness learned the hard way:
  - the bag router NAVIGATES to /cart after an add, so nothing may await inside
    the page across that moment ("Execution context was destroyed");
  - an app adds a "Package Protection" line a few seconds after any cart change,
    so a bundle is measured by its own line properties, never by cart totals;
  - an API-shaped /cart.js request from this bot UA can get Cloudflare's
    challenge instead of JSON, so the cart is read through the page.
Each tier therefore starts from a cleared cart on a freshly loaded page.
"""
import datetime
import json
import sys
from pathlib import Path

import celeste_qa_ua  # noqa: F401  CelesteQAbot, so the run is not counted as a shopper
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')
TIERS = ((1, 6495), (2, 9995), (3, 12995))
READ_CART = ("async () => (await fetch('/cart.js', {headers:{Accept:'application/json'}}))"
             ".json()")


CLEAR_CART = ("async () => { await fetch('/cart/clear.js', {method:'POST',"
              " headers:{Accept:'application/json'}});"
              " return (await (await fetch('/cart.js', {headers:{Accept:'application/json'}}))"
              ".json()).item_count; }")


def tier_run(ctx, page, tier, total):
    page.goto(URL, wait_until='domcontentloaded', timeout=90000)
    page.wait_for_selector('[data-clx-atc]', timeout=45000)
    # Clear through the PAGE. A bare POST to /cart/clear.js from this bot UA can
    # be answered with a challenge instead of clearing, which silently leaves the
    # previous tier's bundle in the cart.
    left = page.evaluate(CLEAR_CART)
    assert left == 0, 'cart did not clear, %s items remain' % left
    page.wait_for_timeout(1500)
    page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="%d"])' % tier).click()
    page.locator('[data-v10-preset]').last.click()
    for position, value in [('2', '7/8 Length'), ('3', 'M')]:
        page.locator('.clx-v10 .pdp-option-selector[data-option-position="%s"]'
                     '[data-option-value="%s"]:visible' % (position, value)).first.click()
    row = {'tier': tier, 'expectedCents': total,
           'slotsVisible': page.locator('[data-v10-group]:visible').count(),
           'buttonPrice': page.locator('[data-clx-atc]:visible .clx-atc-price b').first.inner_text(),
           'buttonText': page.locator('[data-clx-atc]:visible').first.inner_text().replace('\n', ' ')}
    page.locator('[data-clx-atc]:visible').first.click()
    page.wait_for_timeout(9000)   # the add, Shopify's answer, and the router's navigation
    row['pageMessage'] = (page.locator('[data-v10-cart-message]').first.inner_text()
                          if page.locator('[data-v10-cart-message]').count() else None)
    row['rows'] = page.locator('[data-sb-lines] .sb-line').count()
    row['freeRows'] = page.locator('.sb-line__now--free').count()
    row['badges'] = page.locator('[data-sb-lines] .sb-line__tag').all_text_contents()
    cart = page.evaluate(READ_CART)
    # Measure ONE bundle: lines are grouped by the id the page stamps on them, so
    # a stray bundle from another attempt can never be added into this total.
    groups = {}
    for item in cart['items']:
        gid = (item.get('properties') or {}).get('_clx_v10_bundle')
        if gid:
            groups.setdefault(gid, []).append(item)
    row['groupsInCart'] = {gid: len(lines) for gid, lines in groups.items()}
    mine = [lines for lines in groups.values()
            if len(lines) == tier * 2
            and all((i.get('properties') or {}).get('_clx_v10_tier') == str(tier) for i in lines)]
    assert len(mine) == 1, row
    mine = sorted(mine[0], key=lambda i: int((i.get('properties') or {})['_clx_v10_slot']))
    row['bundleLines'] = len(mine)
    row['bundleCents'] = sum(i['final_line_price'] for i in mine)
    row['linePrices'] = [i['final_line_price'] for i in mine]
    row['freeLines'] = sum(1 for i in mine if i['final_line_price'] == 0)
    row['otherLinesInCart'] = [{'title': i['title'], 'cents': i['final_line_price']}
                               for i in cart['items']
                               if not (i.get('properties') or {}).get('_clx_v10_bundle')]
    row['landedOn'] = page.url
    # What the page shows, and what Shopify charges, and nothing refused.
    assert row['slotsVisible'] == tier * 2, row
    assert row['buttonPrice'] == '$%.2f' % (total / 100.0), row
    assert row['pageMessage'] in (None, '', 'Your %d-pair bundle has been added to your bag.'
                                  % (tier * 2)), row
    assert row['bundleLines'] == tier * 2, row
    assert row['bundleCents'] == total, row
    assert row['freeLines'] == tier, row
    assert row['badges'] == ['BUY %d, GET %d FREE' % (tier, tier)] * tier, row
    assert row['linePrices'][1::2] == [0] * tier, row   # the free pair is every odd slot
    return row


def main():
    result = {'url': URL, 'botLabel': 'CelesteQAbot', 'orderPlaced': False, 'tiers': []}
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        ctx = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                                  has_touch=True, is_mobile=True, service_workers='block')
        page = ctx.new_page()
        page.set_default_timeout(45000)
        try:
            page.goto(URL, wait_until='domcontentloaded', timeout=90000)
            page.wait_for_selector('[data-clx-atc]', timeout=45000)
            theme = page.evaluate('window.Shopify.theme')
            assert str(theme['id']) == '146022301747' and theme['role'] == 'main', theme
            result['theme'] = theme
            print('live theme %s role=%s' % (theme['id'], theme['role']), flush=True)
            for selector in ['#shopify-pc__banner__btn-decline:visible',
                             '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
                page.add_locator_handler(page.locator(selector).first,
                                         lambda loc: loc.evaluate('(e)=>e.click()'))
            for tier, total in TIERS:
                row = tier_run(ctx, page, tier, total)
                result['tiers'].append(row)
                print(json.dumps(row), flush=True)
            result['passed'] = True
        finally:
            ctx.request.post('https://celestelamour.com/cart/clear.js', headers={'User-Agent': UA})
            # Never overwrite an earlier run: the storefront's bot gate is
            # intermittent and a blocked run must not erase a passing one.
            (ROOT / ('live-verification-%s.json' % stamp)).write_text(
                json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
            browser.close()
    print('PASS: button, cart rows and the real cart total agree at all three tiers', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
