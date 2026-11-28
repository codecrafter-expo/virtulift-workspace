"""One tier, one page load, one bot cart: usage `python probe_tier.py <1|2|3>`.

The three-tier loop in verify_live_prices.py keeps running into celestelamour.com's
bot gate, which is intermittent for this UA. This does the same measurement for a
single tier and falls back to the myshopify origin, which does not gate it. The
theme assertion (MAIN 146022301747) is what makes the origin interchangeable.
"""
import datetime
import json
import sys
from pathlib import Path

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PATH = '/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
ORIGINS = ['https://5k20rb-1r.myshopify.com', 'https://celestelamour.com']
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')
TOTALS = {1: 6495, 2: 9995, 3: 12995}
READ = "async () => (await fetch('/cart.js', {headers:{Accept:'application/json'}})).json()"
CLEAR = ("async () => { await fetch('/cart/clear.js', {method:'POST', headers:{Accept:'application/json'}});"
         " return (await (await fetch('/cart.js', {headers:{Accept:'application/json'}})).json()).item_count; }")

tier = int(sys.argv[1])
total = TOTALS[tier]
out = {'tier': tier, 'expectedCents': total, 'botLabel': 'CelesteQAbot', 'orderPlaced': False}

with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    ctx = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                              has_touch=True, is_mobile=True, service_workers='block')
    page = ctx.new_page()
    page.set_default_timeout(45000)
    try:
        for origin in ORIGINS:
            try:
                page.goto(origin + PATH, wait_until='domcontentloaded', timeout=90000)
                page.wait_for_selector('[data-clx-atc]', timeout=40000)
                out['origin'] = origin
                break
            except Exception as error:
                out.setdefault('gated', []).append({'origin': origin, 'error': str(error)[:120]})
        assert out.get('origin'), out
        theme = page.evaluate('window.Shopify.theme')
        assert str(theme['id']) == '146022301747' and theme['role'] == 'main', theme
        out['theme'] = theme
        left = page.evaluate(CLEAR)
        assert left == 0, left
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
        out['slotsVisible'] = page.locator('[data-v10-group]:visible').count()
        out['buttonPrice'] = page.locator('[data-clx-atc]:visible .clx-atc-price b').first.inner_text()
        out['buttonText'] = page.locator('[data-clx-atc]:visible').first.inner_text().replace('\n', ' ')
        page.locator('[data-clx-atc]:visible').first.click()
        page.wait_for_timeout(9000)
        out['pageMessage'] = (page.locator('[data-v10-cart-message]').first.inner_text()
                              if page.locator('[data-v10-cart-message]').count() else None)
        out['freeRows'] = page.locator('.sb-line__now--free').count()
        out['badges'] = page.locator('[data-sb-lines] .sb-line__tag').all_text_contents()
        cart = page.evaluate(READ)
        groups = {}
        for item in cart['items']:
            gid = (item.get('properties') or {}).get('_clx_v10_bundle')
            if gid:
                groups.setdefault(gid, []).append(item)
        assert len(groups) == 1, {g: len(v) for g, v in groups.items()}
        mine = sorted(next(iter(groups.values())),
                      key=lambda i: int((i.get('properties') or {})['_clx_v10_slot']))
        out['bundleLines'] = len(mine)
        out['linePrices'] = [i['final_line_price'] for i in mine]
        out['bundleCents'] = sum(out['linePrices'])
        out['otherLinesInCart'] = [{'title': i['title'], 'cents': i['final_line_price']}
                                   for i in cart['items']
                                   if not (i.get('properties') or {}).get('_clx_v10_bundle')]
        out['landedOn'] = page.url
        assert out['slotsVisible'] == tier * 2, out
        assert out['buttonPrice'] == '$%.2f' % (total / 100.0), out
        assert out['pageMessage'] in (None, '', 'Your %d-pair bundle has been added to your bag.' % (tier * 2)), out
        assert out['bundleLines'] == tier * 2 and out['bundleCents'] == total, out
        assert out['linePrices'][1::2] == [0] * tier, out
        assert out['badges'] == ['BUY %d, GET %d FREE' % (tier, tier)] * tier, out
        assert out['freeRows'] == tier, out
        out['passed'] = True
    finally:
        try:
            page.evaluate(CLEAR)
        except Exception:
            pass
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        (ROOT / ('probe-tier%d-%s.json' % (tier, stamp))).write_text(
            json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
        browser.close()
print(json.dumps(out, indent=2))
