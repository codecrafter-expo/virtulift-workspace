"""Tier 3 only, with the page's own message read back, to tell a slow drawer
from a refused bundle."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')

with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    ctx = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                              has_touch=True, is_mobile=True, service_workers='block')
    page = ctx.new_page(); page.set_default_timeout(30000)
    out = {}
    try:
        ctx.request.post('https://celestelamour.com/cart/clear.js', headers={'User-Agent': UA})
        page.goto(URL, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_selector('[data-clx-atc]', timeout=45000)
        page.wait_for_timeout(1500)
        for selector in ['#shopify-pc__banner__btn-decline:visible',
                         '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first, lambda loc: loc.evaluate('(e)=>e.click()'))
        page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="3"])').click()
        page.locator('[data-v10-preset]').last.click()
        for position, value in [('2', '7/8 Length'), ('3', 'M')]:
            page.locator('.clx-v10 .pdp-option-selector[data-option-position="%s"]'
                         '[data-option-value="%s"]:visible' % (position, value)).first.click()
        out['slotsVisible'] = page.locator('[data-v10-group]:visible').count()
        out['buttonPrice'] = page.locator('[data-clx-atc]:visible .clx-atc-price b').first.inner_text()
        page.locator('[data-clx-atc]:visible').first.click()
        page.wait_for_timeout(9000)
        out['pageMessage'] = (page.locator('[data-v10-cart-message]').first.inner_text()
                              if page.locator('[data-v10-cart-message]').count() else None)
        out['drawerOpen'] = page.locator('[data-sb-cart].is-open').count() > 0
        out['rows'] = page.locator('[data-sb-lines] .sb-line').count()
        out['freeRows'] = page.locator('.sb-line__now--free').count()
        out['badges'] = page.locator('[data-sb-lines] .sb-line__tag').all_text_contents()
        # Read the cart through the PAGE, not a bare API request: an API-shaped
        # request from this bot UA gets Cloudflare's challenge instead of JSON.
        cart = page.evaluate("async () => (await fetch('/cart.js', {headers:{Accept:'application/json'}})).json()")
        mine = [i for i in cart['items'] if (i.get('properties') or {}).get('_clx_v10_bundle')]
        out['bundleLines'] = len(mine)
        out['bundleCents'] = sum(i['final_line_price'] for i in mine)
        out['linePrices'] = [i['final_line_price'] for i in mine]
        out['url'] = page.url
    finally:
        ctx.request.post('https://celestelamour.com/cart/clear.js', headers={'User-Agent': UA})
        (ROOT / 'probe-tier3.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
        browser.close()
    print(json.dumps(out, indent=2))
