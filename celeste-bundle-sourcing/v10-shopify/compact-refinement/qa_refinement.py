"""Read-only V10 compact-refinement QA; tagged bot traffic and blocked purchase writes.

Run only after the compact-refinement draft is deployed. Prior V10 QA is immutable.
"""
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import sys

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
V10 = ROOT.parent
OUT = ROOT / 'qa'
FIELDSET = 'section[data-v10-select-offer]'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      'Chrome/131.0.0.0 Safari/537.36 '
      '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
PRICES = {1: '$64.95', 2: '$114.95', 3: '$159.95'}
R = {'checks': [], 'blocked_writes': [], 'page_errors': [],
     'untagged_store_requests': [], 'captures': [], 'fatal_error': None}


def check(name, passed, detail=None):
    R['checks'].append({'name': name, 'passed': bool(passed), 'detail': detail})
    (OUT / 'results.json').write_text(json.dumps(R, indent=2), encoding='utf-8')
    print(('PASS: ' if passed else 'FAIL: ') + name, flush=True)


def dismiss(page):
    for selector in ['[data-clc-close]:visible', '#shopify-pc__banner__btn-decline:visible']:
        for node in page.locator(selector).all():
            try:
                node.click(force=True, timeout=1500)
            except Exception:
                pass


def radio(page, tier):
    return page.locator(f'{FIELDSET} input[data-v10-offer-choice="{tier}"]')


def labels(page):
    return page.locator(f'{FIELDSET} label.v10-offer-option')


def choose_tier(page, tier):
    dismiss(page)
    node = radio(page, tier)
    label = page.locator(f'{FIELDSET} label.v10-offer-option:has(input[data-v10-offer-choice="{tier}"])')
    if not label.count():
        identifier = node.get_attribute('id')
        label = page.locator(f'{FIELDSET} label.v10-offer-option[for="{identifier}"]')
    label.click()
    page.wait_for_timeout(350)


def colours(page):
    return page.locator('[data-v10-group]:visible [data-clx-picked]:visible').all_text_contents()


def fit(page):
    return page.locator('.clx-v10 .pdp-option-selector.active[data-option-position="2"],'
                        '.clx-v10 .pdp-option-selector.active[data-option-position="3"]') \
        .evaluate_all('es=>es.map(e=>[e.dataset.optionPosition,e.dataset.optionValue])')


def cta_price(page):
    node = page.locator('[data-clx-atc]:visible').first
    current = node.locator('.clx-atc-price b')
    return current.inner_text().strip() if current.count() else node.inner_text().strip()


def capture(page, name, selector=FIELDSET):
    dismiss(page)
    if selector:
        page.locator(selector).first.evaluate('(e)=>scrollTo(0,e.getBoundingClientRect().top+scrollY-105)')
    else:
        page.evaluate('scrollTo(0,0)')
    page.wait_for_timeout(200)
    # Hide only Shopify's preview controls in this QA browser, never theme source.
    style = page.add_style_tag(content='#PBarNextFrame,#shopify-preview-bar,shopify-preview-bar,'
                              'iframe#preview-bar-iframe{visibility:hidden!important}')
    page.screenshot(path=str(OUT / name))
    style.evaluate('e=>e.remove()')
    R['captures'].append(name)


def capture_component(page, name):
    dismiss(page)
    page.locator(FIELDSET).evaluate('(e)=>scrollTo(0,e.getBoundingClientRect().top+scrollY-105)')
    page.wait_for_timeout(200)
    clip = page.evaluate('''()=>{
        const a=document.querySelector('[data-v10-select-offer]').getBoundingClientRect(),
              b=document.querySelector('[data-v10-presets]').getBoundingClientRect();
        const x=Math.max(0,Math.min(a.x,b.x)-2),y=Math.max(0,a.y-2);
        return{x,y,width:Math.min(innerWidth-x,Math.max(a.right,b.right)-x+2),height:b.bottom-y+2};
    }''')
    page.screenshot(path=str(OUT / name), clip=clip)
    R['captures'].append(name)


def check_tier(page, tier, prefix=''):
    check(f'{prefix}tier {tier}: native radio selection', radio(page, tier).is_checked()
          and page.locator(f'{FIELDSET} input:checked').count() == 1)
    check(f'{prefix}tier {tier}: {tier * 2} pair selectors',
          page.locator('[data-v10-group]:visible').count() == tier * 2)
    check(f'{prefix}tier {tier}: four matching preset buttons',
          page.locator('button[data-v10-preset]').count() == 4)
    check(f'{prefix}tier {tier}: CTA price', cta_price(page) == PRICES[tier], cta_price(page))


def main_gallery(page):
    return page.locator('.clx-v10 .pdp-media-panel').evaluate('''panel=>({
        images:[...panel.querySelectorAll('.pdp-image-grid .pdp-media-item')].map(e=>({
            id:e.dataset.mediaId||null,alt:e.dataset.mediaAlt||null,
            images:[...e.querySelectorAll('img')].map(i=>({src:i.getAttribute('src'),
                srcset:i.getAttribute('srcset'),alt:i.getAttribute('alt'),
                width:i.getAttribute('width'),height:i.getAttribute('height')}))})),
        thumbs:[...panel.querySelectorAll('.pdp-mobile-media-thumbs button')].map(e=>({
            mediaId:e.dataset.mediaId||null,label:e.getAttribute('aria-label'),
            images:[...e.querySelectorAll('img')].map(i=>({src:i.getAttribute('src'),
                srcset:i.getAttribute('srcset'),alt:i.getAttribute('alt')}))}))
    })''')



def check_refinement(page, width, tier):
    headings = page.locator('.clx-lenhead .pdp-option-heading,'
                            '.pdp-size-heading-row .pdp-option-heading,'
                            '[data-v10-select-offer] h3,[data-v10-presets] h3').evaluate_all('''es=>es.map(e=>{
        const s=getComputedStyle(e);
        return {text:e.textContent.trim(),native:e.matches('.pdp-option-heading'),
            family:s.fontFamily,size:s.fontSize,weight:s.fontWeight,lineHeight:s.lineHeight,color:s.color};
    })''')
    native = [h for h in headings if h['native']]
    added = [h for h in headings if not h['native']]
    keys = ['family','size','weight','lineHeight','color']
    check(f'{width}px tier {tier}: Select Offer and Select Bundle match native headings',
          len(native) == 2 and len(added) == 2
          and all(all(h[k] == native[0][k] for k in keys) for h in headings), headings)
    check(f'{width}px tier {tier}: colour instruction removed from DOM',
          page.locator('.clx-v10 .clx-pair__prompt').count() == 0)
    trust = page.locator('.clx-v10').evaluate(r'''root=>{
        const atc=root.querySelector('[data-clx-atc]'), trusts=[...root.querySelectorAll('.clx-ship__trust')],
            t=root.querySelector('.clx-ship__trust.v10-atc-trust'), a=atc?.getBoundingClientRect(), b=t?.getBoundingClientRect();
        const style=e=>{const s=getComputedStyle(e);return{display:s.display,margin:s.margin,padding:s.padding,
            gap:s.gap,fontFamily:s.fontFamily,fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,color:s.color}};
        return {count:trusts.length,placedCount:root.querySelectorAll('.clx-ship__trust.v10-atc-trust').length,
            items:t?[...t.querySelectorAll(':scope>li')].map(li=>li.textContent.trim().replace(/\s+/g,' ')):[],
            listStyle:t?style(t):null,itemStyles:t?[...t.querySelectorAll(':scope>li')].map(style):[],
            sameForm:!!t&&t.closest('form')===atc?.closest('form')&&!!t.closest('form'),
            immediateSibling:!!t&&atc?.nextElementSibling===t,
            below:!!b&&b.top>=a.bottom-1,gap:b?b.top-a.bottom:null,
            visible:!!b&&b.width>0&&b.height>0,
            withinViewport:!!b&&b.left>=-1&&b.right<=innerWidth+1};
    }''')
    check(f'{width}px tier {tier}: exactly two trust bullets immediately below Add to Bag inside form',
          trust['count'] == 1 and trust['placedCount'] == 1 and len(trust['items']) == 2
          and trust['sameForm'] and trust['immediateSibling'] and trust['below'] and trust['visible']
          and trust['withinViewport'] and 0 <= trust['gap'] <= 20, trust)
    geometry = page.locator('button[data-v10-preset]').evaluate_all('''es=>es.map(e=>{
        const r=e.getBoundingClientRect(),s=getComputedStyle(e);
        return {w:r.width,h:r.height,radius:parseFloat(s.borderTopLeftRadius),
            title:e.querySelector('.v10-preset-title')?.textContent.trim()};
    })''')
    check(f'{width}px tier {tier}: four rectangular preset cards stay near 48px high',
          len(geometry) == 4 and all(46 <= b['h'] <= 50 and b['w'] > b['h']
                                     and b['radius'] <= 6 for b in geometry), geometry)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    access = json.loads((V10 / 'access.private.json').read_text(encoding='utf-8-sig'))
    url = access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
    if not url:
        raise RuntimeError('V10 preview URL is missing from ../access.private.json')
    presets = json.loads((V10.parent / 'v7-shopify/preset-addition/presets.json').read_text(encoding='utf-8-sig'))['tiers']
    with sync_playwright() as p:
        print('Launching tagged Edge QA browser', flush=True)
        browser = p.chromium.launch(channel='msedge', headless=True, timeout=30000)
        context = browser.new_context(viewport={'width':393, 'height':852}, user_agent=UA,
                                      service_workers='block')

        def guard(route):
            req = route.request
            parsed = urlparse(req.url)
            if parsed.hostname in {'celestelamour.com', '5k20rb-1r.myshopify.com'}:
                if 'CelesteQAbot' not in req.headers.get('user-agent', ''):
                    R['untagged_store_requests'].append(parsed.path)
            # Shopify serves a harmless JS asset under /checkouts/internal/.
            # Block document navigation and writes, not GET script preloads.
            checkout = bool(re.search(r'/checkouts?(?:[/.]|$)', parsed.path)) and (
                req.resource_type == 'document' or req.method not in {'GET', 'HEAD', 'OPTIONS'})
            cart_write = req.method not in {'GET', 'HEAD', 'OPTIONS'} and bool(re.search(r'/cart(?:[/.]|$)', parsed.path))
            if checkout or cart_write:
                R['blocked_writes'].append({'method':req.method, 'path':parsed.path})
                route.abort('blockedbyclient')
            else:
                route.continue_()

        context.route('**/*', guard)
        context.route('**/shop.app/**', lambda route: route.abort())
        page = context.new_page()
        page.on('pageerror', lambda error: R['page_errors'].append(str(error)))
        print('Loading V10 draft preview', flush=True)
        page.goto(url, wait_until='domcontentloaded', timeout=90000)
        if '--capture-gallery-baseline' in sys.argv:
            baseline_path = ROOT / 'main-gallery-before.json'
            if baseline_path.exists():
                raise RuntimeError('Gallery baseline already exists; refusing to overwrite it')
            page.wait_for_selector('.clx-v10 [data-v10-presets]', timeout=45000)
            baseline = {}
            for width in [393,1440]:
                page.set_viewport_size({'width':width,'height':1000})
                page.wait_for_timeout(500)
                baseline[str(width)] = main_gallery(page)
                capture(page, f'main-gallery-before-{width}.png', None)
            baseline_path.write_text(json.dumps(baseline, indent=2)+'\n', encoding='utf-8')
            print(json.dumps({width:{'images':len(value['images']),'thumbs':len(value['thumbs'])}
                              for width,value in baseline.items()}), flush=True)
            context.close()
            browser.close()
            return
        if '--measure-native' in sys.argv:
            page.wait_for_selector('.clx-lenhead .pdp-option-heading', timeout=45000)
            for width in [393,1440]:
                page.set_viewport_size({'width':width,'height':1000})
                page.wait_for_timeout(200)
                values = page.locator('.clx-lenhead .pdp-option-heading,.pdp-size-heading-row .pdp-option-heading').evaluate_all('''es=>es.map(e=>{
                    const s=getComputedStyle(e);return{text:e.textContent.trim(),fontFamily:s.fontFamily,
                    fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,color:s.color};})''')
                print(json.dumps({'width':width,'headings':values}), flush=True)
            context.close()
            browser.close()
            return
        page.wait_for_selector(FIELDSET, timeout=45000)
        page.wait_for_selector('.clx-v10 [data-v10-presets]', timeout=30000)
        dismiss(page)
        baseline = json.loads((ROOT / 'main-gallery-before.json').read_text(encoding='utf-8'))
        for width in [393,1440]:
            page.set_viewport_size({'width':width,'height':1000})
            page.wait_for_timeout(500)
            actual_gallery = main_gallery(page)
            check(f'{width}px main hero and thumbnail URLs/order match predeployment baseline',
                  actual_gallery == baseline[str(width)], {'images':len(actual_gallery['images']),
                                                         'thumbs':len(actual_gallery['thumbs'])})
            capture(page, f'main-gallery-after-{width}.png', None)
        page.set_viewport_size({'width':393,'height':852})
        check('V10 isolated namespace retained', page.locator('.clx-v10').count() == 1
              and page.locator('.clx-v7,.clx-v8').count() == 0)
        check('Old green banner and sale/cards/gift sections removed',
              page.locator('.clx-v10 .clx-pair__offer,.clx-v10 .v10-sale,.clx-v10 .v10-tiers,.clx-v10 .v10-gifts').count() == 0)
        check('Exactly one Select Offer section', page.locator(FIELDSET).count() == 1)
        semantics = page.locator(FIELDSET).evaluate('''e=>({
            heading:e.querySelector('h3')?.textContent.trim(),
            headingId:e.querySelector('h3')?.id,
            groupLabel:e.querySelector('[role="radiogroup"]')?.getAttribute('aria-labelledby'),
            inputs:[...e.querySelectorAll('input[data-v10-offer-choice]')].map(i=>({
                tier:i.dataset.v10OfferChoice,type:i.type,name:i.name,labels:i.labels?.length||0})),
            labels:[...e.querySelectorAll('label.v10-offer-option')].map(l=>l.textContent.trim())
        })''')
        check('Native named radio group with three associated labels',
              len(semantics['inputs']) == 3 and len(semantics['labels']) == 3
              and {i['tier'] for i in semantics['inputs']} == {'1','2','3'}
              and all(i['type'] == 'radio' and i['labels'] == 1 and i['name'] for i in semantics['inputs'])
              and len({i['name'] for i in semantics['inputs']}) == 1, semantics)
        check('Radio group is named by the Select Offer heading',
              bool(semantics['heading']) and 'select offer' in semantics['heading'].lower()
              and semantics['headingId'] == semantics['groupLabel'], semantics['heading'])
        preset_heading = page.locator('[data-v10-presets] h3').inner_text().strip()
        check('Preset heading is Select Bundle', preset_heading.lower() == 'select bundle', preset_heading)
        check('Preset helper paragraph removed', page.locator('.v10-presets-help').count() == 0)
        check('Long preset colour-list elements removed', page.locator('.v10-preset-colours').count() == 0)
        check_tier(page, 2, 'Default ')
        capture(page, 'compact-393-first-fold.png', None)

        for position, value in [('2','Full Length'),('3','M')]:
            option = page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible')
            check(f'Native fit option {value} retained', option.count() > 0)
            if option.count():
                dismiss(page)
                option.first.click()
        expected_fit = fit(page)
        check('Native M and Full Length selected', sorted(expected_fit) == [['2','Full Length'],['3','M']], expected_fit)

        for tier in [1,2,3]:
            choose_tier(page, tier)
            check_tier(page, tier)
            actual_ids = page.locator('button[data-v10-preset]').evaluate_all('es=>es.map(e=>e.dataset.v10Preset)')
            check(f'Tier {tier}: only its four presets are rendered', actual_ids == [p['id'] for p in presets[str(tier)]], actual_ids)
            for pack in presets[str(tier)]:
                dismiss(page)
                page.locator(f'button[data-v10-preset="{pack["id"]}"]').click()
                page.wait_for_timeout(100)
                check(pack['id'] + ': exact preset colours and pressed state',
                      colours(page) == pack['colors'] and page.locator(f'button[data-v10-preset="{pack["id"]}"]').get_attribute('aria-pressed') == 'true', colours(page))
                check(pack['id'] + ': native fit unchanged', fit(page) == expected_fit)
            dismiss(page)
            page.locator('[data-clx-atc]:visible').first.click()
            page.locator('.v10-review[open]').wait_for(timeout=10000)
            review = page.locator('.v10-review').inner_text()
            check(f'Tier {tier}: retained draft review gate with correct price and count',
                  f'Your {tier * 2}-pair bundle' in review and PRICES[tier] in review
                  and 'Nothing has been added' in review)
            check(f'Tier {tier}: review carries native fit', 'Full Length' in review and ' · M' in review)
            page.locator('.v10-review button').first.click()

        # Customize the sixth pair, then hide and reveal it by changing tiers.
        choose_tier(page, 3)
        before_custom = colours(page)
        replacement = 'Hot Fudge' if before_custom[-1] != 'Hot Fudge' else 'Carbon'
        dismiss(page)
        page.locator(f'[data-clx-card="free3"][data-clx-colour="{replacement}"]:visible').click()
        page.wait_for_timeout(120)
        custom = colours(page)
        check('Custom sixth-pair colour changes only its pair',
              custom[:-1] == before_custom[:-1] and custom[-1] == replacement, custom)
        check('Customization clears preset highlight', page.locator('button[data-v10-preset][aria-pressed="true"]').count() == 0)
        choose_tier(page, 1)
        check('Tier 1 retains first two customized bundle colours', colours(page) == custom[:2], colours(page))
        choose_tier(page, 3)
        check('Custom colours persist through tier 3 to 1 to 3', colours(page) == custom, colours(page))
        check('Native fit survives tier switching and customization', fit(page) == expected_fit)

        choose_tier(page, 1)
        radio(page, 1).focus()
        for key, target in [('ArrowRight',2),('ArrowRight',3),('ArrowLeft',2)]:
            page.keyboard.press(key)
            page.wait_for_timeout(120)
            check_tier(page, target, 'Keyboard ')
            check(f'Keyboard {key}: focus follows checked radio {target}',
                  radio(page, target).evaluate('e=>document.activeElement===e'))
        check('Keyboard offer changes preserve native fit', fit(page) == expected_fit)

        for width,height in [(320,852),(393,852),(1440,1000)]:
            page.set_viewport_size({'width':width, 'height':height})
            page.wait_for_timeout(150)
            for tier in [1,2,3]:
                choose_tier(page, tier)
                check_tier(page, tier, f'{width}px ')
                check_refinement(page, width, tier)
                layout = page.locator(FIELDSET).evaluate('''e=>({
                    viewportOverflow:document.documentElement.scrollWidth>innerWidth+1,
                    fieldsetOverflow:e.scrollWidth>e.clientWidth+1,
                    labels:[...e.querySelectorAll('label.v10-offer-option')].map(l=>{
                        const r=l.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,overflow:l.scrollWidth>l.clientWidth+1}})
                })''')
                boxes = layout['labels']
                one_row = len(boxes) == 3 and max(b['y'] for b in boxes) - min(b['y'] for b in boxes) < 1
                separated = len(boxes) == 3 and all(boxes[i]['right'] <= boxes[i+1]['x'] + 1 for i in [0,1])
                check(f'{width}px tier {tier}: three offer segments in one row without overflow',
                      one_row and separated and not layout['viewportOverflow']
                      and not layout['fieldsetOverflow'] and all(not b['overflow'] for b in boxes), layout)
                check(f'{width}px tier {tier}: every offer target at least 44px',
                      all(b['w'] >= 44 and b['h'] >= 44 for b in boxes), boxes)
                palette = page.locator(FIELDSET).evaluate('''e=>({
                    selected:getComputedStyle(e.querySelector('input:checked+.v10-offer-label')).backgroundColor,
                    badgeColor:getComputedStyle(e.querySelector('.v10-offer-saving')).color,
                    badgeBackground:getComputedStyle(e.querySelector('.v10-offer-saving')).backgroundColor,
                    badgeBorder:getComputedStyle(e.querySelector('.v10-offer-saving')).borderTopStyle
                })''')
                badge_ok = (palette['badgeColor'] == 'rgb(112, 112, 112)' and palette['badgeBorder'] == 'dashed') if tier == 1 else (palette['badgeBackground'] == 'rgb(0, 87, 44)' and palette['badgeColor'] == 'rgb(255, 255, 255)')
                check(f'{width}px tier {tier}: mint selection and tier-specific savings badge',
                      palette['selected'] == 'rgb(218, 236, 227)' and badge_ok, palette)
                fonts = page.locator(FIELDSET).evaluate('''e=>[...e.querySelectorAll('.v10-offer-label,.v10-offer-label>span')].map(n=>{
                    const s=getComputedStyle(n);return{text:n.textContent.trim(),family:s.fontFamily,size:s.fontSize,weight:s.fontWeight};
                })''')
                expected_font_size = '12px' if width < 359 else ('14px' if width >= 768 else '13px')
                check(f'{width}px tier {tier}: label and child text retain intended typography',
                      all('DM Sans' in f['family'] and f['size'] == expected_font_size and f['weight'] == '600' for f in fonts), fonts)
                preset_layout = page.locator('[data-v10-presets]').evaluate('''e=>({
                    overflow:e.scrollWidth>e.clientWidth+1,
                    cards:[...e.querySelectorAll('button[data-v10-preset]')].map(b=>{
                        const r=b.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,
                            overflow:b.scrollWidth>b.clientWidth+1||b.scrollHeight>b.clientHeight+1,
                            dots:[...b.querySelectorAll('.v10-preset-swatches i')].map(d=>{
                                const q=d.getBoundingClientRect(),s=getComputedStyle(d);return{w:q.width,h:q.height,
                                    visible:s.display!=='none'&&s.visibility!=='hidden'&&Number(s.opacity)>0,
                                    contained:q.left>=r.left-.5&&q.right<=r.right+.5&&q.top>=r.top-.5&&q.bottom<=r.bottom+.5};})};})
                })''')
                cards = preset_layout['cards']
                check(f'{width}px tier {tier}: four presets remain in one compact row',
                      len(cards) == 4 and max(b['y'] for b in cards)-min(b['y'] for b in cards) < 1
                      and all(cards[i]['right'] <= cards[i+1]['x']+1 for i in range(3))
                      and not preset_layout['overflow'] and all(not b['overflow'] for b in cards), preset_layout)
                check(f'{width}px tier {tier}: preset targets at least 44px and all colour dots visible',
                      len(cards) == 4 and all(b['w'] >= 44 and b['h'] >= 44 and len(b['dots']) == tier*2
                      and all(d['w'] > 0 and d['h'] > 0 and d['visible'] and d['contained'] for d in b['dots']) for b in cards), cards)
                check(f'{width}px tier {tier}: no long preset colour lists return', page.locator('.v10-preset-colours').count() == 0)
                check(f'{width}px tier {tier}: native size and length persist', fit(page) == expected_fit)
                capture(page, f'compact-{width}-tier-{tier}.png')
                if width == 393:
                    capture(page, f'compact-393-tier-{tier}-atc.png', '[data-clx-atc]')
                    capture_component(page, f'compact-393-tier-{tier}-component.png')
            if width == 1440:
                columns = page.locator('.clx-v10 .pdp-image-grid').evaluate('e=>getComputedStyle(e).gridTemplateColumns')
                check('Desktop retains original two-column image grid', len(columns.split()) == 2, columns)

        check('All storefront requests identify as CelesteQAbot', not R['untagged_store_requests'], R['untagged_store_requests'])
        purchase_attempts = [w for w in R['blocked_writes'] if w['path'] != '/cart/update.js']
        check('No cart-add or checkout request attempted', not purchase_attempts,
              {'purchase_attempts':purchase_attempts,'blocked_background_cart_updates':len(R['blocked_writes']),'purchase_writes_sent':0})
        errors = [e for e in R['page_errors'] if 'serviceWorker' not in e and 'allow-same-origin' not in e]
        check('No application JavaScript errors', not errors, errors)
        context.close()
        browser.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        R['fatal_error'] = re.sub(r'https?://[^\s]+', '[URL omitted]', f'{type(error).__name__}: {error}')
        print(R['fatal_error'], flush=True)
    finally:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / 'results.json').write_text(json.dumps(R, indent=2), encoding='utf-8')
        summary = {'passed':sum(c['passed'] for c in R['checks']),
                   'failed':[c['name'] for c in R['checks'] if not c['passed']],
                   'fatal_error':R['fatal_error'], 'captures':R['captures'],
                   'blocked_writes':R['blocked_writes'], 'purchase_writes_sent':0}
        (ROOT / 'qa-summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8', newline='\n')
        print(json.dumps(summary, indent=2), flush=True)
    if summary['failed'] or summary['fatal_error']:
        raise SystemExit(1)
