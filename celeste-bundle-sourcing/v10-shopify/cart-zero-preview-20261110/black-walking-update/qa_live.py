"""Verify the LIVE cart walking pose with isolated CelesteQAbot traffic.

Derived from qa_preview.py. Pinned to MAIN 146022301747 / role main so it
cannot pass against the draft, and the viewport list is widened to the full
Pro/Pro Max and short-height set the deployment prompt asks for.
"""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa-live'
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'


def main():
    OUT.mkdir(exist_ok=True)
    result = {'url': URL, 'botLabel': 'CelesteQAbot', 'orderPlaced': False, 'tiers': []}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        context = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA, has_touch=True, is_mobile=True, service_workers='block')
        page = context.new_page()
        page.set_default_timeout(30000)
        print('Opening fresh unpublished theme', flush=True)
        page.goto(URL, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_selector('[data-clx-atc]', timeout=45000)
        theme = page.evaluate('window.Shopify.theme')
        assert str(theme['id']) == '146022301747', theme
        assert theme['role'] == 'main', theme
        result['theme'] = theme
        page.wait_for_timeout(1200)
        for selector in ['#shopify-pc__banner__btn-decline:visible', '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first, lambda loc: loc.evaluate('(e)=>e.click()'))
        try:
            for tier, total, preset in ((1, 6495, 'all-black'), (2, 11495, 'all-black'), (3, 15995, 'all-black'), (2, 11495, 'mixed')):
                page.locator(f'label.v10-offer-option:has(input[data-v10-offer-choice="{tier}"])').click()
                presets = page.locator('[data-v10-preset]')
                (presets.first if preset == 'all-black' else presets.last).click()
                for position, value in [('2', '7/8 Length'), ('3', 'M')]:
                    page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible').first.click()
                gallery_before = page.locator('.pdp-media-panel img').evaluate_all('(imgs)=>imgs.map(i=>i.getAttribute("src"))')
                assert gallery_before, 'Main gallery was not located'
                page.locator('[data-clx-atc]:visible').first.click()
                page.wait_for_selector('[data-sb-cart].is-open')
                page.wait_for_function('(n)=>document.querySelectorAll("[data-sb-lines] .sb-line").length===n', arg=tier*2)
                page.wait_for_timeout(500)
                cart = context.request.get('https://celestelamour.com/cart.js', headers={'User-Agent': UA}).json()
                free_prices = page.locator('.sb-line__now--free').all_text_contents()
                badges = page.locator('[data-sb-lines] .sb-line__tag').all_text_contents()
                shipping = page.locator('[data-sb-ship]').inner_text()
                assert free_prices == ['$0.00'] * tier, free_prices
                assert badges == [f'BUY {tier}, GET {tier} FREE'] * tier, badges
                assert shipping == 'FREE', shipping
                assert cart['total_price'] == total, (tier, cart['total_price'])
                assert cart['item_count'] == tier*2, cart['item_count']
                assert len(cart['items']) == tier*2, len(cart['items'])
                assert page.locator('.pdp-media-panel img').evaluate_all('(imgs)=>imgs.map(i=>i.getAttribute("src"))') == gallery_before, 'Main gallery changed during cart opening'
                page.wait_for_function('''()=>[...document.querySelectorAll('[data-sb-lines] .sb-line__img')].every(i=>i.complete&&i.naturalWidth>0)''')
                thumbnails = page.locator('[data-sb-lines] .sb-line').evaluate_all('''rows=>rows.map(r=>({variant:r.querySelector('.sb-line__v').textContent,src:r.querySelector('.sb-line__img').src,loaded:r.querySelector('.sb-line__img').naturalWidth>0,free:r.classList.contains('sb-line--free')}))''')
                black = [t for t in thumbnails if t['variant'].split(' · ')[0] == 'Black']
                assert len(black) == (tier*2 if preset == 'all-black' else 1), thumbnails
                for thumbnail in thumbnails:
                    assert ('clx-v8-black-walking-reference' in thumbnail['src']) == (thumbnail['variant'].split(' · ')[0] == 'Black'), thumbnail
                if preset == 'all-black':
                    assert any(t['free'] for t in black) and any(not t['free'] for t in black)
                upsell_sources = page.locator('.sb-up__img').evaluate_all('(imgs)=>imgs.map(i=>i.src)')
                assert all('clx-v8-black-walking-reference' not in src for src in upsell_sources)
                row = {'tier': tier, 'preset': preset, 'totalCents': cart['total_price'], 'itemCount': cart['item_count'], 'freePrices': free_prices, 'badges': badges, 'shipping': shipping, 'screenshots': [], 'thumbnailChecks': thumbnails, 'mainGalleryUnchanged': True, 'upsellImagesUnaffected': True}
                row['layoutChecks'] = []
                for width, height in ((393, 852), (430, 932), (402, 874), (440, 956),
                                      (393, 700), (375, 620), (1440, 1000)):
                    page.set_viewport_size({'width': width, 'height': height})
                    page.wait_for_timeout(300)
                    page.locator('[data-sb-lines]').evaluate('(e)=>e.scrollTop=0')
                    layout = page.evaluate('''() => {
                      const bounds = e => { const r=e.getBoundingClientRect(); return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}; };
                      const intersects = (a,b) => a.left < b.right-1 && b.left < a.right-1 && a.top < b.bottom-1 && b.top < a.bottom-1;
                      return [...document.querySelectorAll('[data-sb-lines] .sb-line')].map(line => {
                        const price=line.querySelector('.sb-line__now'), right=line.querySelector('.sb-line__right'), meta=line.querySelector('.sb-line__meta--v10'), rm=line.querySelector('.sb-line__rm');
                        const card=bounds(line), pr=bounds(right), mr=bounds(meta), rr=bounds(rm), pcs=getComputedStyle(price);
                        const children=[...meta.children].map(bounds);
                        return {free:line.classList.contains('sb-line--free'), fontSize:pcs.fontSize, fontWeight:pcs.fontWeight, priceText:price.textContent,
                          priceOverlapsRemove:intersects(pr,rr), priceOverlapsMeta:intersects(pr,mr),
                          priceInside:pr.right<=card.right-7 && pr.left>=card.left,
                          metaInside:children.every(r=>r.right<=card.right-7 && r.left>=card.left),
                          metaOneRow:children.every(r=>Math.abs((r.top+r.bottom)/2-(children[0].top+children[0].bottom)/2)<2),
                          overflow:line.scrollWidth>line.clientWidth+1, card, price:pr, remove:rr};
                      });
                    }''')
                    paid = [line for line in layout if not line['free']][0]
                    for line in layout:
                        assert line['fontSize'] == paid['fontSize'] and line['fontWeight'] == paid['fontWeight'], line
                        assert not line['priceOverlapsRemove'] and not line['priceOverlapsMeta'], line
                        assert line['priceInside'] and line['metaInside'] and not line['overflow'], line
                        assert line['metaOneRow'], line
                    row['layoutChecks'].append({'width': width, 'height': height, 'rows': len(layout), 'priceFontSize': paid['fontSize'], 'priceFontWeight': paid['fontWeight'], 'overlap': False, 'overflow': False, 'metadataSingleRow': True})
                    name = f'cart-{width}x{height}-tier-{tier}-{preset}.png'
                    page.screenshot(path=str(OUT / name))
                    if tier == 2 and preset == 'mixed' and (width, height) in ((393, 852), (430, 932)):
                        page.locator('[data-sb-cart]').screenshot(path=str(OUT / f'cart-preview-{width}.png'))
                    row['screenshots'].append(name)
                result['tiers'].append(row)
                print(json.dumps(row), flush=True)
                page.locator('[data-sb-remove-set]').first.click()
                page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===0')
                empty = context.request.get('https://celestelamour.com/cart.js', headers={'User-Agent': UA}).json()
                assert empty['item_count'] == 0
                row['removeBundleVerified'] = True
                page.locator('[data-sb-close]').first.click()
                page.set_viewport_size({'width': 393, 'height': 852})
            result['passed'] = True
        finally:
            context.request.post('https://celestelamour.com/cart/clear.js', headers={'User-Agent': UA})
            (OUT / 'results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
            (ROOT / 'live-validation.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
            browser.close()
        print('PASS: black walking pose on paid/free rows, mixed colors, gallery protection, responsive layout, removal and totals', flush=True)


if __name__ == '__main__':
    main()
