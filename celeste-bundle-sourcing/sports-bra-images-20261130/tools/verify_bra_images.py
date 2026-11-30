"""Do the sports-bra lines render a photo in the bag, and the right one?

Before: product 8085767815219 had no media and no variant images, so every bra
line drew Shopify's blank placeholder in the bag and at checkout while the
legging lines showed photos. Shopify takes a line image from the VARIANT first,
the product's featured image second; there was neither.

This adds the pack the way a shopper does - from the card in the bag - and reads
both what the DOM draws and what /cart.js reports for each bra line.

Runs against the myshopify origin: celestelamour.com answers /cart.js with
Cloudflare's 429 for the CelesteQAbot label.

usage: python verify_bra_images.py
"""
import datetime
import json
from pathlib import Path

import celeste_qa_ua  # noqa: F401  CelesteQAbot
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ORIGIN = 'https://5k20rb-1r.myshopify.com'
PATH = '/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')
BRA_PRODUCT = 8085767815219
READ = "async () => (await fetch('/cart.js', {headers:{Accept:'application/json'}})).json()"
DOM_LINES = r"""() => [...document.querySelectorAll('[data-sb-lines] .sb-line')]
    .map(l => { const t = (l.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60);
                const img = l.querySelector('img');
                return {line: t, src: img ? (img.currentSrc || img.src) : null,
                        natural: img ? img.naturalWidth : null}; })"""

out = {'origin': ORIGIN, 'botLabel': 'CelesteQAbot', 'orderPlaced': False}
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    ctx = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                              has_touch=True, is_mobile=True, service_workers='block')
    page = ctx.new_page()
    page.set_default_timeout(60000)
    try:
        for attempt in range(3):
            try:
                page.goto(ORIGIN + PATH, wait_until='domcontentloaded', timeout=120000)
                page.wait_for_selector('[data-clx-atc]', timeout=60000)
                break
            except Exception:
                if attempt == 2:
                    raise
        theme = page.evaluate('window.Shopify.theme')
        assert str(theme['id']) == '146022301747' and theme['role'] == 'main', theme
        out['theme'] = theme
        page.wait_for_timeout(1500)
        for selector in ['#shopify-pc__banner__btn-decline:visible',
                         '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first,
                                     lambda loc: loc.evaluate('(e)=>e.click()'))
        # Something has to be in the bag before the pack card is reachable.
        page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="1"])').click()
        page.locator('[data-v10-preset]').last.click()
        for position, value in [('2', '7/8 Length'), ('3', 'M')]:
            page.locator('.clx-v10 .pdp-option-selector[data-option-position="%s"]'
                         '[data-option-value="%s"]:visible' % (position, value)).first.click()
        page.locator('[data-clx-atc]:visible').first.click()
        page.wait_for_timeout(9000)

        card = page.locator('[data-sb-bra-add], [data-sb-pack-add], button:has-text("Add 3")').first
        out['cardFound'] = card.count() > 0
        if out['cardFound']:
            card.click()
            page.wait_for_timeout(8000)
        # What the shopper SEES is the point, and it needs no cart API: a blank
        # placeholder has no <img> or a zero-width one.
        out['domImages'] = page.evaluate(DOM_LINES)
        bra_rows = [d for d in out['domImages'] if 'sports bra' in d['line'].lower()]
        out['braRowsInDom'] = bra_rows
        # /cart.js is a bonus - this bot label gets Cloudflare's challenge on it
        # often enough that it cannot be the gate on a verification.
        try:
            cart = page.evaluate(READ)
            bras = [i for i in cart['items'] if i.get('product_id') == BRA_PRODUCT]
            out['braLines'] = [{
                'variantId': i.get('variant_id'), 'title': i.get('variant_title'),
                'cents': i.get('final_line_price'), 'image': i.get('image'),
                'featuredImage': (i.get('featured_image') or {}).get('url')} for i in bras]
        except Exception as error:
            out['cartJsonUnavailable'] = str(error)[:120]
            out['braLines'] = None
        drawn = [d for d in bra_rows if d['src'] and (d['natural'] or 0) > 0]
        out['braRowsDrawn'] = len(drawn)
        out['passed'] = bool(bra_rows) and len(drawn) == len(bra_rows)
    finally:
        (ROOT / ('bra-cart-%s.json' % stamp)).write_text(
            json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
        browser.close()
print(json.dumps(out, indent=2)[:2600])
