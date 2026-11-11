"""Render an ephemeral cart-footer preview; never deploy or submit checkout."""
import json
from pathlib import Path

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'


def main():
    result = {'mode': 'browser-only visual preview', 'themeChanged': False,
              'orderPlaced': False, 'botLabel': 'CelesteQAbot', 'views': []}
    with sync_playwright() as p:
        print('Opening isolated bot-labelled preview browser', flush=True)
        browser = p.chromium.launch(channel='msedge', headless=True)
        context = browser.new_context(viewport={'width': 393, 'height': 852},
                                      user_agent=UA, has_touch=True, is_mobile=True,
                                      service_workers='block')
        page = context.new_page()
        page.set_default_timeout(20000)
        try:
            print('Loading product', flush=True)
            page.goto(URL, wait_until='domcontentloaded', timeout=60000)
            page.wait_for_selector('[data-clx-atc]', timeout=30000)
            result['theme'] = page.evaluate('window.Shopify.theme')
            print('Loaded current main theme', flush=True)
            assert result['theme']['role'] == 'main', result['theme']
            for selector in ['#shopify-pc__banner__btn-decline:visible', '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
                page.add_locator_handler(page.locator(selector).first, lambda loc: loc.evaluate('(e)=>e.click()'))
            page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="2"])').click()
            page.locator('button[data-v10-preset]').last.click()
            for position, value in [('2', '7/8 Length'), ('3', 'M')]:
                page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible').first.click()
            with page.expect_response(lambda r: '/cart/add' in r.url, timeout=30000) as add:
                page.locator('[data-clx-atc]:visible').first.click()
            result['cartAddStatus'] = add.value.status
            print('Cart response: ' + str(add.value.status), flush=True)
            assert add.value.status == 200, 'Cart request failed; no retries.'
            page.wait_for_selector('[data-sb-cart].is-open')
            page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===4')
            page.wait_for_function('''()=>[...document.querySelectorAll('[data-sb-lines] .sb-line__img')].every(i=>i.complete&&i.naturalWidth>0)''')
            page.wait_for_timeout(800)
            assert page.locator('[data-sb-total]').inner_text() == '$114.95'
            page.add_style_tag(content=(ROOT / 'preview.css').read_text(encoding='utf-8'))
            page.evaluate('''() => {
                const root=document.querySelector('[data-sb-cart]');
                root.querySelector('.sb-cart__tot span').textContent='Subtotal';
                root.querySelector('[data-sb-go]').textContent='Continue to checkout →';
                const note=document.createElement('p');
                note.className='cart-preview-tax';
                note.textContent='Taxes calculated at checkout';
                root.querySelector('.sb-cart__tot').after(note);
                const saved=root.querySelector('[data-sb-saved]');
                if(saved) saved.closest('.sb-cart__row').hidden=true;
            }''')
            for width, height in [(393, 852), (430, 932)]:
                page.set_viewport_size({'width': width, 'height': height})
                page.wait_for_timeout(300)
                page.locator('[data-sb-lines]').evaluate('(e)=>e.scrollTop=0')
                evidence = page.evaluate('''() => {
                    const r=document.querySelector('[data-sb-cart]'), t=r.querySelector('[data-sb-total]'), b=r.querySelector('[data-sb-go]');
                    const tb=t.getBoundingClientRect(), bb=b.getBoundingClientRect();
                    return {total:t.textContent, totalSize:getComputedStyle(t).fontSize,
                            totalWeight:getComputedStyle(t).fontWeight, button:b.textContent,
                            buttonSize:getComputedStyle(b).fontSize,
                            footer:r.querySelector('[data-sb-foot]').innerText,
                            totalAboveButton:tb.bottom<bb.top,
                            buttonInViewport:bb.bottom<=innerHeight,
                            noHorizontalOverflow:r.scrollWidth<=r.clientWidth};
                }''')
                assert evidence['total'] == '$114.95'
                assert evidence['totalSize'] == '20px'
                assert evidence['button'] == 'Continue to checkout →'
                assert evidence['footer'].count('$114.95') == 1
                assert evidence['totalAboveButton'] and evidence['buttonInViewport'] and evidence['noHorizontalOverflow']
                filename = f'proposed-cart-{width}.png'
                page.locator('[data-sb-cart]').screenshot(path=str(ROOT / filename))
                evidence.update({'width': width, 'height': height, 'screenshot': filename})
                result['views'].append(evidence)
            result['passed'] = True
        finally:
            print('Clearing isolated QA cart', flush=True)
            result['isolatedCartClearStatus'] = context.request.post('https://celestelamour.com/cart/clear.js', headers={'User-Agent': UA}, timeout=15000).status
            (ROOT / 'preview-validation.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
            browser.close()
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
