"""Read-only V10 Shopify draft QA. Bot traffic; all cart/checkout writes blocked."""
from pathlib import Path
from urllib.parse import urlparse
import json
import re

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      'Chrome/130.0.0.0 Safari/537.36 '
      '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
R = {'checks': [], 'blocked_writes': [], 'page_errors': [], 'captures': []}


def check(name, ok, detail=None):
    R['checks'].append({'name': name, 'passed': bool(ok), 'detail': detail})
    (OUT / 'results.json').write_text(json.dumps(R, indent=2), encoding='utf-8')
    print(('PASS: ' if ok else 'FAIL: ') + name, flush=True)


def dismiss(page):
    for selector in ['[data-clc-close]:visible', '#shopify-pc__banner__btn-decline:visible']:
        for node in page.locator(selector).all():
            try:
                node.click(force=True, timeout=1500)
            except Exception:
                try:
                    node.evaluate('e=>e.click()')
                except Exception:
                    pass


def colours(page):
    return page.locator('[data-v10-group]:visible [data-clx-picked]:visible').all_text_contents()


def fit(page):
    return page.locator('.clx-v10 .pdp-option-selector.active[data-option-position="2"],'
                        '.clx-v10 .pdp-option-selector.active[data-option-position="3"]') \
        .evaluate_all('es=>es.map(e=>[e.dataset.optionPosition,e.dataset.optionValue])')


def capture(page, name, selector=None, offset=110):
    dismiss(page)
    if selector:
        page.locator(selector).first.evaluate('(e,n)=>scrollTo(0,e.getBoundingClientRect().top+scrollY-n)', offset)
    else:
        page.evaluate('scrollTo(0,0)')
    page.wait_for_timeout(250)
    dismiss(page)
    style = page.add_style_tag(content='#PBarNextFrame,#shopify-preview-bar,shopify-preview-bar,'
                              'iframe#preview-bar-iframe{visibility:hidden!important}')
    page.screenshot(path=str(OUT / name))
    style.evaluate('e=>e.remove()')
    R['captures'].append(name)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    access = json.loads((ROOT / 'access.private.json').read_text(encoding='utf-8-sig'))
    url = access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
    if not url:
        raise RuntimeError('V10 preview URL is missing from access.private.json')
    config = json.loads((ROOT / 'config.json').read_text(encoding='utf-8-sig')) if (ROOT / 'config.json').exists() else {}
    tier = int(config.get('fixed_tier', 2))
    count = tier * 2
    prices = {1: '$64.95', 2: '$114.95', 3: '$159.95'}
    presets = json.loads((ROOT.parent / 'v7-shopify/preset-addition/presets.json').read_text(encoding='utf-8-sig'))['tiers'][str(tier)]
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        context = browser.new_context(viewport={'width':393,'height':852}, user_agent=UA, service_workers='block')

        def guard(route):
            req = route.request
            path = urlparse(req.url).path
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)', path):
                R['blocked_writes'].append(path)
                route.abort('blockedbyclient')
            else:
                route.continue_()

        context.route('**/*', guard)
        context.route('**/shop.app/**', lambda route: route.abort())
        page = context.new_page()
        page.on('pageerror', lambda error: R['page_errors'].append(str(error)))
        page.goto(url, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_selector('.clx-v10 [data-v10-presets]', timeout=45000)
        page.wait_for_selector('[data-clx-product-details]', timeout=30000)
        dismiss(page)
        check('V10 initialized in its own namespace', page.locator('.clx-v10').count()==1 and page.locator('.clx-v7,.clx-v8').count()==0)
        check('Offer header, cards, gifts and host removed from DOM', page.locator('[data-v10-offers],.v10-sale,.v10-tiers,.v10-gifts,[data-v10-tier]').count()==0)
        check(f'Fixed bundle has {count} visible manual pair selectors', page.locator('[data-v10-group]:visible').count()==count)
        check('Four ready-made presets retained', page.locator('button[data-v10-preset]').count()==4)
        check('Native shared size and length blocks retained', page.locator('[data-hl-block="length_selector"]:visible').count()==1 and page.locator('[data-hl-block="size_selector"]:visible').count()==1)
        pos = page.locator('[data-v10-presets]').evaluate('e=>({before:e.previousElementSibling?.className,after:e.nextElementSibling?.dataset.v10Group})')
        check('Presets stay between hint and pair cards', 'clx-pair__prompt' in pos['before'] and pos['after']=='1', pos)
        capture(page, 'v10-393-first-fold.png')
        capture(page, 'v10-393-preset-picker.png', '.clx-pair__prompt')
        print('Initial V10 screenshots ready in v10-shopify/qa.', flush=True)

        for position, value in [('2','Full Length'),('3','M')]:
            button = page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible')
            check(f'Native fit option {value} exists', button.count()>0)
            if button.count():
                dismiss(page)
                button.first.click()
        before_fit = fit(page)
        check('Shared size and length are selected', len(before_fit)==2, before_fit)
        for pack in presets:
            dismiss(page)
            page.locator(f'button[data-v10-preset="{pack["id"]}"]').click()
            page.wait_for_timeout(200)
            actual = colours(page)
            check(pack['id']+': all pair colours match exact preset', actual==pack['colors'], actual)
            check(pack['id']+': selected state and fit preserved', page.locator(f'button[data-v10-preset="{pack["id"]}"]').get_attribute('aria-pressed')=='true' and fit(page)==before_fit)
        previous = colours(page)
        replacement = 'Hot Fudge' if previous[1]!='Hot Fudge' else 'Volcanic Ash'
        page.locator(f'[data-clx-card="free"][data-clx-colour="{replacement}"]:visible').click()
        page.wait_for_timeout(200)
        manual = colours(page)
        check('Manual override changes only the selected pair', manual[1]==replacement and manual[:1]+manual[2:]==previous[:1]+previous[2:], manual)
        check('Manual customization clears preset highlight', page.locator('button[data-v10-preset][aria-pressed="true"]').count()==0)
        check('Manual customization preserves native fit', fit(page)==before_fit)

        for width,height in [(393,852),(320,852),(1440,1000)]:
            page.set_viewport_size({'width':width,'height':height})
            page.wait_for_timeout(250)
            dismiss(page)
            page.locator('button[data-v10-preset]').first.click()
            layout = page.locator('[data-v10-presets]').evaluate('''e=>({
                overflow:document.documentElement.scrollWidth>innerWidth+1,
                cards:[...e.querySelectorAll('button')].map(b=>{const r=b.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,overflow:b.scrollWidth>b.clientWidth+1}})
            })''')
            cards = layout['cards']
            check(f'{width}px: two equal preset columns without overflow', not layout['overflow'] and len(cards)==4 and all(not c['overflow'] for c in cards) and abs(cards[0]['w']-cards[1]['w'])<1 and abs(cards[0]['y']-cards[1]['y'])<1 and cards[2]['y']>cards[0]['y'], layout)
            check(f'{width}px: pair count remains fixed', page.locator('[data-v10-group]:visible').count()==count)
            capture(page, f'v10-{width}-picker.png', '.clx-pair__prompt')
            details = page.locator('[data-clx-product-details]')
            check(f'{width}px: four details rows remain', details.locator(':scope > details').count()==4)
            placement = details.evaluate('''e=>{const root=e.closest('.clx-v10'),cta=root.querySelector('[data-clx-atc]').closest('[data-hl-block="add_to_bag"]'),service=root.querySelector('[data-hl-block="shipping_returns"]');return{afterCTA:cta.nextElementSibling===e,beforeServices:service.previousElementSibling===e}}''')
            check(f'{width}px: details placement preserved', placement['afterCTA'] if width<768 else placement['beforeServices'], placement)
            capture(page, f'v10-{width}-details.png', '[data-clx-product-details]')
            if width==1440:
                gallery = page.locator('.pdp-image-grid').evaluate('e=>({columns:getComputedStyle(e).gridTemplateColumns,images:[...e.querySelectorAll(".pdp-media-item.is-visible img")].filter(i=>i.getBoundingClientRect().height>0).map(i=>({width:i.width,height:i.height,loaded:i.complete&&i.naturalWidth>0}))})')
                check('Desktop gallery remains two columns with portrait media', len(gallery['columns'].split())==2 and any(i['height']>i['width'] for i in gallery['images']), gallery)
                capture(page, 'v10-1440-first-fold.png')

        page.set_viewport_size({'width':393,'height':852})
        for index in range(4):
            row = page.locator('[data-clx-product-details] > details').nth(index)
            dismiss(page)
            row.locator('summary').click()
            check(f'Detail row {index+1} opens alone', row.get_attribute('open') is not None and page.locator('[data-clx-product-details] > details[open]').count()==1)
        first_images = page.locator('[data-v10-group]:visible [data-clx-strip] img:first-child').evaluate_all('es=>es.map(e=>({loaded:e.complete&&e.naturalWidth>0,src:!!e.getAttribute("src")}))')
        check('Active pair gallery photos loaded', len(first_images)==count and all(i['loaded'] for i in first_images), first_images)
        dismiss(page)
        page.locator('[data-clx-atc]:visible').first.click()
        page.locator('.v10-review[open]').wait_for(timeout=10000)
        review = page.locator('.v10-review').inner_text()
        check('CTA still opens draft-only bundle review at fixed price', f'Your {count}-pair bundle' in review and prices[tier] in review and 'Nothing has been added' in review, {'count':count,'price':prices[tier]})
        check('Review contains selected native fit', 'Full Length' in review and ' · M' in review)
        page.locator('.v10-review button').click()
        check('No purchase request was attempted', all(path=='/cart/update.js' for path in R['blocked_writes']), {'blocked_background_updates':len(R['blocked_writes']),'writes_sent':0})
        app_errors = [error for error in R['page_errors'] if 'serviceWorker' not in error and 'allow-same-origin' not in error]
        check('No new application JavaScript errors', not app_errors, app_errors)
        context.close()
        browser.close()
    summary = {'passed':sum(c['passed'] for c in R['checks']), 'failed':[c['name'] for c in R['checks'] if not c['passed']], 'captures':R['captures']}
    (ROOT/'qa-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)
    if summary['failed']:
        raise SystemExit(1)


if __name__=='__main__':
    main()
