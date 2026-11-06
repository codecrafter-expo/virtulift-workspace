"""Draft-only V8 pack picker QA. All cart/checkout writes are blocked locally.

Reads access.private.json: {"v8_preview_url": "..."}. Never prints that URL.
Run only after deployment: python -u celeste-bundle-sourcing/v8-shopify/qa_interactions.py
"""
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import sys
import time

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa' / 'pack-interactions'
OUT.mkdir(parents=True, exist_ok=True)
BOT_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          'Chrome/130.0.0.0 Safari/537.36 '
          '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
STORE_HOSTS = {'celestelamour.com', 'www.celestelamour.com', '5k20rb-1r.myshopify.com'}
PRICES = ['$64.95','$114.95','$159.95']
REPORT = {'checks': [], 'measurements': [], 'page_errors': [], 'blocked_writes': [],
          'bot_header_failures': [], 'captures': [], 'completed': False}


def persist():
    (OUT / 'results.json').write_text(json.dumps(REPORT, indent=2), encoding='utf-8')


def check(name, predicate, detail=None):
    ok = bool(predicate)
    item = {'name': name, 'passed': ok}
    if detail is not None:
        item['detail'] = detail
    REPORT['checks'].append(item)
    persist()
    print(('PASS' if ok else 'FAIL') + ': ' + name, flush=True)
    return ok


def require(name, predicate, detail=None):
    if not check(name, predicate, detail):
        raise AssertionError(name)


def close_marketing(page):
    for selector in ['[data-clc-close]:visible', '#shopify-pc__banner__btn-decline:visible']:
        candidate = page.locator(selector)
        if candidate.count():
            try:
                candidate.first.click(timeout=2500, force=True)
            except Exception:
                if candidate.count():
                    candidate.first.evaluate('(e)=>e.click()')
    decline = page.get_by_role('button', name='Decline', exact=True)
    if decline.count() and decline.first.is_visible():
        try:
            decline.first.click(timeout=2500, force=True)
        except Exception:
            if decline.count():
                decline.first.evaluate('(e)=>e.click()')


def state(page):
    return page.evaluate("document.querySelector('.v8-packs-ready').__v8Packs.getState()")


def selections(page):
    return page.evaluate("document.querySelector('.v8-packs-ready').__v8Packs.selections().map(p=>({role:p.role,colour:p.colour,size:p.size,length:p.length,hasVariant:!!p.variant,available:p.variant?.available!==false}))")


def tier(page, n):
    close_marketing(page)
    page.locator(f'[data-v8-tier="{n}"]').click()
    page.wait_for_function("n=>document.querySelector('.v8-packs-ready').__v8Packs.getState().tier===n", arg=n)
    page.wait_for_timeout(160)


def choose_shared_size(page, size):
    """Follow the new progressive fit UI without programmatically showing controls."""
    if all(p['size']==size for p in state(page)['pairs']):
        return
    if not page.locator('.v8-shared-fit').is_visible():
        require('unconfigured bundle offers size selection',page.locator('[data-pack-continue]').inner_text()=='Choose Legging Sizes')
        page.locator('[data-pack-continue]').click()
    require('Choose Legging Sizes reveals shared fit',page.locator('.v8-shared-fit').is_visible())
    page.locator('[data-shared-size]').filter(has_text=re.compile('^'+re.escape(size)+'$')).click()


def screenshot(page, name, target=None):
    close_marketing(page)
    if target:
        page.locator(target).first.evaluate("e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-100)")
    page.wait_for_timeout(250)
    # Preview bars are suppressed ONLY for the capture, never during assertions.
    style = page.add_style_tag(content='iframe#preview-bar-iframe,#shopify-preview-bar,shopify-preview-bar,#PBarNextFrame{visibility:hidden!important}')
    page.screenshot(path=str(OUT / f'{name}.png'))
    style.evaluate('(e)=>e.remove()')
    REPORT['captures'].append(name + '.png')
    persist()


def layout(page, width, n):
    data = page.evaluate('''()=>{
      const rect=e=>{const r=e.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
      const picker=document.querySelector('.v8-pack-picker'),grid=picker.querySelector('.v8-pair-grid');
      return{viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,picker:rect(picker),grid:rect(grid),gridOverflow:grid.scrollWidth>grid.clientWidth+1,
        cards:[...grid.querySelectorAll('[data-edit-pair]')].map(e=>({...rect(e),label:e.getAttribute('aria-label').split(',')[0].replace('Customize ',''),colour:e.querySelector('b').textContent,free:e.getAttribute('aria-label').startsWith('Customize free')})),
        tileDecorationCount:grid.querySelectorAll('.v8-tile-label,.v8-tile-free,.v8-tile-edit').length,
        giftGridOverflow:document.querySelector('.v8-gift-grid').scrollWidth>document.querySelector('.v8-gift-grid').clientWidth+1,
        legacyVisible:[...document.querySelectorAll('.v8-packs-ready [data-clx-pair],.v8-packs-ready .pdp-length-option-block,.v8-packs-ready .pdp-size-option-block')].filter(e=>e.getClientRects().length).length,
        nativeGalleryColumns:getComputedStyle(document.querySelector('.pdp-image-grid')).gridTemplateColumns,
        offerRects:[...document.querySelectorAll('.v8-tier-top')].map(e=>({artRight:e.querySelector('.v8-products').getBoundingClientRect().right,copyLeft:e.querySelector('.v8-copy').getBoundingClientRect().left,copyRight:e.querySelector('.v8-copy').getBoundingClientRect().right,priceLeft:e.querySelector('.v8-price').getBoundingClientRect().left}))};
    }''')
    data.update({'width': width, 'tier': n})
    REPORT['measurements'].append(data)
    check(f'{width}px tier {n}: no page/grid/gift horizontal overflow', data['scrollWidth'] <= width + 1 and not data['gridOverflow'] and not data['giftGridOverflow'], {'scrollWidth': data['scrollWidth']})
    expected_labels = [f'pair {i+1}' for i in range(n)] + [f'free pair {i+1}' for i in range(n)]
    cards = data['cards']
    check(f'{width}px tier {n}: paid/free order', [c['label'] for c in cards] == expected_labels and [c['free'] for c in cards] == [False]*n + [True]*n)
    check(f'{width}px tier {n}: clean photo-and-colour cards',data['tileDecorationCount']==0)
    check(f'{width}px tier {n}: fit panel collapsed after tier change',not page.locator('.v8-shared-fit').is_visible())
    if n in [1,2]:
        row_ok = max(c['y'] for c in cards)-min(c['y'] for c in cards) < 2
    else:
        row_ok = (max(c['y'] for c in cards[:n])-min(c['y'] for c in cards[:n]) < 2 and
                  max(c['y'] for c in cards[n:])-min(c['y'] for c in cards[n:]) < 2 and
                  cards[n]['y'] >= cards[0]['bottom']-1)
    check(f'{width}px tier {n}: compact row layout', row_ok)
    check(f'{width}px tier {n}: legacy picker replaced once', data['legacyVisible'] == 0)
    check(f'{width}px tier {n}: offer image/copy/price separation', all(r['artRight'] <= r['copyLeft']+1 and r['copyRight'] <= r['priceLeft']+1 for r in data['offerRects']))
    if width <= 390:
        check(f'{width}px tier {n}: picker within two mobile frames', data['picker']['h'] <= 2*844-200, {'height': round(data['picker']['h'])})
    if width == 1440:
        check('desktop: native two-column gallery preserved', len(data['nativeGalleryColumns'].split()) == 2, data['nativeGalleryColumns'])


def main():
    access = json.loads((ROOT / 'access.private.json').read_text(encoding='utf-8-sig'))
    url = access['v8_preview_url']
    if urlparse(url).hostname not in STORE_HOSTS:
        raise ValueError('Preview URL is not on an authorized Celeste store host.')
    url+=('&' if '?' in url else '?')+'_v8qa='+str(int(time.time()))
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge')
        context = browser.new_context(viewport={'width':390,'height':844}, user_agent=BOT_UA, has_touch=True, service_workers='block')
        def guard(route):
            request = route.request
            path = urlparse(request.url).path
            if request.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)', path):
                REPORT['blocked_writes'].append({'method':request.method,'path':path})
                route.abort('blockedbyclient')
            else:
                route.continue_()
        context.route('**/*', guard)
        context.route('**/shop.app/**', lambda route:route.abort())
        page = context.new_page()
        page.set_default_timeout(12000)
        def request_seen(request):
            if urlparse(request.url).hostname in STORE_HOSTS:
                if 'CelesteQAbot' not in request.headers.get('user-agent',''):
                    REPORT['bot_header_failures'].append({'path':urlparse(request.url).path})
        page.on('request', request_seen)
        page.on('pageerror', lambda error: REPORT['page_errors'].append(str(error)[:500]))
        response = page.goto(url, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_selector('.v8-pack-picker', timeout=30000)
        page.wait_for_function("!!document.querySelector('.v8-packs-ready')?.__v8Packs", timeout=20000)
        require('V8 runtime mounted', page.locator('[data-v8-offers]').count()==1 and page.locator('.v8-pack-picker').count()==1, {'http':response.status if response else None,'tier':state(page)['tier']})
        print('RUNTIME READY: V8 offer + pack controller initialized.', flush=True)
        close_marketing(page)
        config = json.loads(page.locator('[data-v8-packs-config]').text_content())
        expected_colours = [c['name'] for c in config['colors']]
        require('six configured colours', len(expected_colours)==6)
        require('initial UI starts with Pick Your Colors',page.locator('.v8-pack-picker').evaluate('(e)=>e.firstElementChild.classList.contains("v8-preset-heading")'))
        require('shared fit is initially hidden',not page.locator('.v8-shared-fit').is_visible())
        require('initial visible CTA asks for sizes',page.locator('[data-pack-continue]').inner_text()=='Choose Legging Sizes')
        # Capture the supplier default before any customisation/all-one-colour tests.
        tier(page,3)
        default_six=state(page)
        check('fresh six-pair preset is supplier default',[x['color'] for x in default_six['pairs']]==config['tiers']['3'][0]['colors'])
        screenshot(page,'fresh-default-six-pair-mobile','.v8-pack-picker')
        page.set_viewport_size({'width':1440,'height':1000})
        screenshot(page,'fresh-default-six-pair-desktop','.v8-pack-picker')
        page.set_viewport_size({'width':390,'height':844})
        for image in page.locator('.v8-pair-tile img').all():
            image.wait_for(state='visible')
            page.wait_for_function('(i)=>i.complete&&i.naturalWidth>0',arg=image.element_handle())
        expected_tiles=config.get('tileImages',{})
        actual_tiles=page.locator('.v8-pair-tile').evaluate_all('(es)=>es.map(e=>({colour:e.querySelector("b").textContent,src:e.querySelector("img").getAttribute("src")}))')
        check('tiles use configured approved walking images',all(not expected_tiles.get(x['colour']) or x['src']==expected_tiles[x['colour']] for x in actual_tiles),{'colours':[x['colour'] for x in actual_tiles]})
        # Reinitialize after clean captures so the size-inheritance check really enters an unvisited tier.
        page.reload(wait_until='domcontentloaded',timeout=90000)
        page.wait_for_function("!!document.querySelector('.v8-packs-ready')?.__v8Packs",timeout=30000)
        close_marketing(page)
        # Prove the request fence works before any CTA tests. This never reaches Shopify.
        before = len(REPORT['blocked_writes'])
        blocked = page.evaluate("async()=>{try{await fetch('/cart/add.js',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[]})});return false}catch(e){return true}}")
        require('cart POST blocked in local browser', blocked and len(REPORT['blocked_writes'])==before+1)

        # Shared fit, preset selection and new-tier initialization.
        tier(page,1)
        size_buttons = page.locator('[data-shared-size]').evaluate_all('(es)=>es.map(e=>e.dataset.sharedSize)')
        shared_size = 'M' if 'M' in size_buttons else size_buttons[0]
        choose_shared_size(page,shared_size)
        require('one size selection configures both pairs', all(x['size']==shared_size for x in state(page)['pairs']))
        tier(page,3)
        check('new tier inherits shared size', all(x['size']==shared_size for x in state(page)['pairs']))
        for n in [1,2,3]:
            tier(page,n)
            choose_shared_size(page,shared_size)
            preset_ids = page.locator('[data-pack]').evaluate_all('(es)=>es.map(e=>e.dataset.pack)')
            check(f'tier {n}: four preset choices', len(preset_ids)==4, {'count':len(preset_ids)})
            recipes = {x['id']:x['colors'] for x in config['tiers'][str(n)]}
            for preset in preset_ids:
                page.locator(f'[data-pack="{preset}"]').click()
                current = state(page)
                check(f'tier {n} preset {preset}: exact colours, fit retained', [x['color'] for x in current['pairs']]==recipes[preset] and all(x['size']==shared_size for x in current['pairs']))
                check(f'tier {n} preset {preset}: selected-chip state', page.locator(f'[data-pack="{preset}"]').get_attribute('aria-pressed')=='true')

        # Editing is transactional; More/Less and per-pair draft controls.
        tier(page,3)
        before_state = state(page)
        page.locator('[data-edit-pair="1"]').click()
        dialog = page.locator('.v8-pack-dialog')
        require('tap opens native modal', dialog.evaluate('(e)=>e.open'))
        check('dialog opening focuses close button', page.locator('[data-sheet-close]').evaluate('(e)=>e===document.activeElement'))
        check('modal locks background scroll', page.evaluate("getComputedStyle(document.documentElement).overflow==='hidden'"))
        check('collapsed swatches show three colours', page.locator('[data-sheet-color]').count()==3)
        page.locator('[data-more-colours]').click()
        check('More reveals all six colours', page.locator('[data-sheet-color]').count()==6 and page.locator('[data-more-colours]').get_attribute('aria-expanded')=='true')
        screenshot(page,'mobile-customizer-more')
        different = next(c for c in expected_colours if c!=before_state['pairs'][1]['color'])
        page.locator(f'[data-sheet-color="{different}"]').click()
        check('colour selection remains a draft', state(page)==before_state)
        page.locator('[data-more-colours]').click()
        check('Less keeps selected colour available', page.locator('[data-sheet-color]').count()==3 and page.locator(f'[data-sheet-color="{different}"]').count()==1)
        page.locator('[data-sheet-close]').click()
        check('X cancels draft changes', state(page)==before_state and not dialog.evaluate('(e)=>e.open'))
        check('focus restored to edited card', page.locator('[data-edit-pair="1"]').evaluate('(e)=>e===document.activeElement'))
        page.locator('[data-edit-pair="1"]').click()
        page.locator('[data-more-colours]').click()
        page.locator(f'[data-sheet-color="{different}"]').click()
        # Use valid size/length already chosen; error is a real stock mismatch if disabled.
        require('valid customized pair can save', page.locator('[data-save-pair]').is_enabled(), {'colour':different,'size':shared_size})
        page.locator('[data-save-pair]').click()
        after_save = state(page)
        check('Save changes edits only chosen pair', after_save['pairs'][1]['color']==different and all(after_save['pairs'][i]==before_state['pairs'][i] for i in range(6) if i!=1))
        customized_state = state(page)
        tier(page,1)
        tier(page,3)
        check('returning to tier restores customization', state(page)==customized_state)

        # Escape and backdrop cancellation, with no saved changes.
        page.locator('[data-edit-pair="0"]').click()
        page.keyboard.press('Escape')
        check('Escape closes without changing bundle', not dialog.evaluate('(e)=>e.open') and state(page)==customized_state)
        page.locator('[data-edit-pair="0"]').click()
        rect = dialog.bounding_box()
        if rect and rect['y']>8:
            page.mouse.click(5, max(1,rect['y']-5))
            check('backdrop closes without changing bundle', not dialog.evaluate('(e)=>e.open') and state(page)==customized_state)
        else:
            page.locator('[data-sheet-close]').click()
            check('backdrop test has exposed backdrop', False, {'reason':'dialog covers entire viewport'})

        # Apply-all is explicit and confirms all affected dimensions.
        page.locator('[data-edit-pair="1"]').click()
        page.locator('[data-apply-all]').click()
        require('Apply all opens confirmation', page.locator('[data-confirm-all]').count()==1 and page.locator('.v8-apply-confirm').is_visible())
        confirmation = page.locator('.v8-apply-confirm').inner_text()
        check('confirmation identifies colour, size, length and six pairs', different in confirmation and shared_size in confirmation and state(page)['pairs'][1]['length'] in confirmation and '6' in confirmation)
        check('confirmation has not changed bundle', state(page)==customized_state)
        screenshot(page,'mobile-apply-all-confirm')
        page.locator('[data-cancel-all]').click()
        check('Keep editing cancels only confirmation', dialog.evaluate('(e)=>e.open') and state(page)==customized_state and page.locator('[data-apply-all]').count()==1)
        page.locator('[data-apply-all]').click()
        page.locator('[data-confirm-all]').click()
        check('confirmed Apply all updates every pair', all(x==customized_state['pairs'][1] for x in state(page)['pairs']))
        check('Apply all dismisses modal and restores focus', not dialog.evaluate('(e)=>e.open') and page.locator('[data-edit-pair="1"]').evaluate('(e)=>e===document.activeElement'))

        # No server cart write: existing preview CTA should show a review only.
        ready = selections(page)
        if all(x['hasVariant'] and x['available'] for x in ready):
            writes_before = len(REPORT['blocked_writes'])
            check('ready bundle exposes new Add To Cart CTA',page.locator('[data-pack-continue]').inner_text()=='Add To Cart')
            check('legacy CTA remains hidden',not page.locator('[data-clx-atc]').is_visible())
            page.locator('[data-pack-continue]').click()
            page.wait_for_timeout(250)
            check('configured CTA stays in draft review', page.locator('.v8-review[open]').count()==1 and len(REPORT['blocked_writes'])==writes_before)
            if page.locator('.v8-review[open]').count():
                review = page.locator('.v8-review').inner_text()
                expected_review='${:.2f}'.format(state(page).get('pricing',{}).get('subtotal',15995)/100)
                check('draft review contains six-pair offer total', '6-pair bundle' in review and expected_review in review)
                page.locator('.v8-close').click()
        else:
            check('configured choices map to available variants', False, ready)

        # Responsive tiers, four presets, no horizontal scrolling for item cards.
        for width in [320,390,768,1440]:
            page.set_viewport_size({'width':width,'height':844 if width<768 else 1000})
            page.wait_for_timeout(200)
            for n in [1,2,3]:
                tier(page,n)
                # Restore each first preset before review screenshots, never the all-brown test state.
                page.locator('[data-pack]').first.click()
                layout(page,width,n)
                expected_price='${:.2f}'.format(state(page).get('pricing',{}).get('subtotal',[6495,11495,15995][n-1])/100)
                picker_total=page.locator('.v8-pack-order strong')
                if not picker_total.count():picker_total=page.locator('.v8-pack-total>strong')
                check(f'{width}px tier {n}: approved new price', page.locator('[data-v8-price]').inner_text()==expected_price and picker_total.inner_text()==expected_price)
                check(f'{width}px tier {n}: shipping always unlocked', page.locator('.v8-shipping .v8-lock').count()==0 and page.locator('.v8-shipping').count()==1)
                if width==390:
                    screenshot(page,f'mobile-tier-{n}-compact','.v8-pack-picker')
            if width in [390,1440]:
                screenshot(page,f'v8-{width}-offers','[data-v8-offers]')
                screenshot(page,f'v8-{width}-picker','.v8-pack-picker')
                page.locator('[data-edit-pair="0"]').click()
                screenshot(page,f'v8-{width}-modal')
                page.locator('[data-sheet-close]').click()
        # Native main-gallery assets must be identical to the before snapshot.
        native_path = ROOT/'native-gallery.json'
        if native_path.exists():
            expected=json.loads(native_path.read_text(encoding='utf-8'))
            mapping={r['alt']:r['url'].split('?')[0] for r in expected}
            actual=page.locator('.pdp-image-grid .pdp-media-item[data-media-alt]').evaluate_all('(es)=>es.map(e=>({alt:e.dataset.mediaAlt,url:e.querySelector("img").src.split("?")[0]}))')
            check('native gallery media unchanged', len(actual)==len(expected) and all(mapping.get(r['alt'])==r['url'] for r in actual), {'expected':len(expected),'actual':len(actual)})
        baseline_errors=[e for e in REPORT['page_errors'] if 'serviceWorker' in e and 'allow-same-origin' in e]
        new_errors=[e for e in REPORT['page_errors'] if e not in baseline_errors]
        REPORT['known_baseline_iframe_errors']=len(baseline_errors)
        check('no new uncaught JavaScript errors',not new_errors,new_errors)
        check('all store requests labelled CelesteQAbot', not REPORT['bot_header_failures'], REPORT['bot_header_failures'][:5])
        REPORT['completed']=True
        persist()
        context.close()
        browser.close()


def diagnose(targeted=False):
    """Targeted stylesheet and purchase-path audit; does not repeat the suite."""
    result={'cart_requests':[], 'initiators':[], 'styles':{}, 'purchase_controls':[], 'targeted_checks':[]}
    url=json.loads((ROOT/'access.private.json').read_text())['v8_preview_url']
    url+=('&' if '?' in url else '?')+'_v8qa='+str(int(time.time()))
    phase='initial-load'
    def safe_url(value):
        parsed=urlparse(value)
        return parsed.netloc+parsed.path
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':390,'height':844},user_agent=BOT_UA,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                body={}
                try: body=json.loads(req.post_data or '{}')
                except Exception: pass
                result['cart_requests'].append({'phase':phase,'path':urlparse(req.url).path,'keys':list(body) if isinstance(body,dict) else [],'attributeKeys':list(body.get('attributes',{})) if isinstance(body,dict) else []})
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda r:r.abort())
        page=context.new_page()
        cdp=context.new_cdp_session(page)
        cdp.send('Network.enable')
        def initiator(event):
            req=event['request']
            if req['method'] not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req['url']).path):
                stack=event.get('initiator',{}).get('stack',{})
                frames=[]
                while stack and len(frames)<12:
                    frames.extend({'function':x.get('functionName'),'file':safe_url(x.get('url','')),'line':x.get('lineNumber')} for x in stack.get('callFrames',[]))
                    stack=stack.get('parent')
                result['initiators'].append({'phase':phase,'path':urlparse(req['url']).path,'type':event.get('initiator',{}).get('type'),'frames':frames[:12]})
        cdp.on('Network.requestWillBeSent',initiator)
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('.v8-pack-picker',timeout=30000)
        page.wait_for_timeout(1200)
        phase='overlay-dismissal'
        close_marketing(page)
        phase='style-diagnostics'
        (OUT/'diagnostics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        page.locator('[data-v8-tier="3"]').evaluate('(e)=>e.click()')
        page.locator('[data-pack-continue]').evaluate('(e)=>e.click()')
        page.locator('[data-shared-size="M"]').evaluate('(e)=>e.click()')
        props=['display','width','minWidth','maxWidth','height','minHeight','flex','flexShrink','gap','padding','whiteSpace','fontFamily','fontSize','fontWeight','lineHeight','color','backgroundColor','border','boxSizing','appearance']
        def styles(selector):
            return page.locator(selector).evaluate_all('(es,props)=>es.map(e=>({text:e.innerText?.slice(0,80),rect:e.getBoundingClientRect().toJSON(),styles:Object.fromEntries(props.map(p=>[p,getComputedStyle(e)[p]]))}))',props)
        for selector in ['.v8-fit-top','.v8-fit-top>label','.v8-fit-top select','.v8-shared-fit .v8-fit-heading','.v8-shared-fit .v8-fit-heading b']:
            result['styles'][selector]=styles(selector)
        page.locator('[data-edit-pair="0"]').evaluate('(e)=>e.click()')
        for selector in ['.v8-sheet-actions','[data-save-pair]','[data-apply-all]','.v8-sheet-length>label','.v8-sheet-length select','.v8-sheet-fields .v8-fit-heading','.v8-sheet-fields .v8-fit-heading b']:
            result['styles'][selector]=styles(selector)
        if targeted:
            def record(name, passed, detail=None):
                result['targeted_checks'].append({'name':name,'passed':bool(passed),'detail':detail})
                (OUT/'diagnostics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
                print(('PASS' if passed else 'FAIL')+': '+name,flush=True)
            record('Length control is compact',result['styles']['.v8-fit-top>label'][0]['rect']['height']<=48,result['styles']['.v8-fit-top>label'][0]['rect'])
            record('Length select native min-height removed',result['styles']['.v8-fit-top select'][0]['styles']['minHeight'] in ['0px','auto'])
            record('main Size value remains at least14px',float(result['styles']['.v8-shared-fit .v8-fit-heading b'][0]['styles']['fontSize'].replace('px',''))>=14)
            primary=result['styles']['[data-save-pair]'][0]['styles']
            record('Save changes is white and bold',primary['color']=='rgb(255, 255, 255)' and int(primary['fontWeight'])>=600,primary)
            barstyle=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe{visibility:hidden!important}')
            page.screenshot(path=str(OUT/'targeted-mobile-modal-collapsed.png'))
            barstyle.evaluate('(e)=>e.remove()')
            initial=state(page)
            page.locator('[data-more-colours]').click()
            barstyle=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe{visibility:hidden!important}')
            page.screenshot(path=str(OUT/'targeted-mobile-modal-expanded.png'))
            barstyle.evaluate('(e)=>e.remove()')
            choices=page.locator('[data-sheet-color]').evaluate_all('(es)=>es.map(e=>e.dataset.sheetColor)')
            changed=next(c for c in choices if c!=initial['pairs'][0]['color'])
            page.locator(f'[data-sheet-color="{changed}"]').click()
            new_size=page.locator('[data-sheet-size]').evaluate_all('(es)=>es.map(e=>e.dataset.sheetSize).find(s=>s!=="M")')
            page.locator(f'[data-sheet-size="{new_size}"]').click()
            page.locator('[data-sheet-guide]').click()
            page.wait_for_timeout(200)
            chart=page.locator('[data-size-chart-modal][aria-hidden="false"]')
            record('size guide opens while editor is suspended',chart.count()==1 and not page.locator('.v8-pack-dialog').evaluate('(e)=>e.open'))
            if chart.count():
                chart.locator('button[data-size-chart-close]').click()
                page.wait_for_function("document.querySelector('.v8-pack-dialog')?.open",timeout=3000)
                record('editor returns with draft colour and size',page.locator(f'[data-sheet-color="{changed}"]').get_attribute('aria-pressed')=='true' and page.locator(f'[data-sheet-size="{new_size}"]').get_attribute('aria-pressed')=='true')
                record('guide roundtrip leaves committed bundle unchanged',state(page)==initial)
                record('guide return restores focused guide control',page.locator('[data-sheet-guide]').evaluate('(e)=>e===document.activeElement'))
            # Only colour changes should reset the horizontal gallery.
            gallery=page.locator('.v8-sheet-gallery')
            gallery.evaluate('(e)=>e.scrollLeft=140')
            page.wait_for_timeout(150)
            scroll_before=gallery.evaluate('(e)=>e.scrollLeft')
            page.locator('[data-more-colours]').click()
            page.wait_for_timeout(150)
            record('More/Less preserves gallery swipe position',abs(gallery.evaluate('(e)=>e.scrollLeft')-scroll_before)<5,{'before':scroll_before,'after':gallery.evaluate('(e)=>e.scrollLeft')})
            style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe{visibility:hidden!important}')
            page.screenshot(path=str(OUT/'targeted-mobile-modal.png'))
            style.evaluate('(e)=>e.remove()')
        page.locator('[data-sheet-close]').evaluate('(e)=>e.click()')
        if targeted:
            record('cancel after guide leaves bundle unchanged',state(page)==initial)
        phase='purchase-path-audit'
        result['purchase_controls']=page.evaluate('''()=>[...document.querySelectorAll('button,input[type="submit"],a[href*="checkout"]')].filter(e=>/add.{0,8}(cart|bag)|buy it now|checkout/i.test(e.innerText||e.value||'')).map(e=>({tag:e.tagName,id:e.id,class:e.className,text:(e.innerText||e.value).slice(0,120),disabled:e.disabled,visible:!!e.getClientRects().length,formId:e.form?.id,formAction:e.form?.getAttribute('action'),attrs:[...e.attributes].filter(a=>a.name.startsWith('data-')).map(a=>[a.name,a.value]),rect:e.getBoundingClientRect().toJSON()}))''')
        result['cart_forms']=page.evaluate(r'''()=>[...document.querySelectorAll('form')].filter(e=>/cart\/add|checkout/.test(e.getAttribute('action')||'')).map(e=>({id:e.id,action:e.getAttribute('action'),method:e.method,visible:!!e.getClientRects().length,submitControls:[...e.querySelectorAll('button[type="submit"],input[type="submit"]')].map(x=>({text:x.innerText||x.value,visible:!!x.getClientRects().length,disabled:x.disabled}))}))''')
        for width in [320,390,1440]:
            page.set_viewport_size({'width':width,'height':844 if width<768 else 900})
            page.locator('[data-v8-tier="3"]').evaluate('(e)=>e.click()')
            page.locator('[data-pack-continue]').first.scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe{visibility:hidden!important}')
            page.screenshot(path=str(OUT/f'diagnostic-purchase-{width}.png'))
            style.evaluate('(e)=>e.remove()')
            if targeted:
                page.locator('.v8-pack-picker').evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-95)')
                page.wait_for_timeout(250)
                style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe{visibility:hidden!important}')
                page.screenshot(path=str(OUT/f'targeted-picker-{width}.png'))
                style.evaluate('(e)=>e.remove()')
                record(f'{width}px remains free of horizontal overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
                record(f'{width}px shared fit starts collapsed',not page.locator('.v8-shared-fit').is_visible())
        page.wait_for_timeout(1000)
        (OUT/'diagnostics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        browser.close()
    print(json.dumps({'requests':result['cart_requests'],'initiators':result['initiators'],'purchaseControls':result['purchase_controls'],'report':str(OUT/'diagnostics.json')},ensure_ascii=True),flush=True)


def v7_sanity():
    access=json.loads((ROOT/'access.private.json').read_text())
    result={'v7_sanity':False,'page_errors':[],'blocked_writes':[]}
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':390,'height':844},user_agent=BOT_UA,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                result['blocked_writes'].append(urlparse(req.url).path)
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        page.on('pageerror',lambda error:result['page_errors'].append(str(error)[:500]))
        page.goto(access['v7_preview_url'],wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-v7-offers]',timeout=30000)
        page.wait_for_timeout(2000)
        close_marketing(page)
        result['prices']=[]
        for n,expected in enumerate(PRICES,start=1):
            page.locator(f'[data-v7-tier="{n}"]').click()
            header=page.locator('[data-v7-price]').inner_text()
            card=page.locator(f'[data-v7-tier="{n}"] .v7-price b').inner_text()
            cta=page.locator('[data-clx-atc] .clx-atc-price b').inner_text()
            result['prices'].append({'tier':n,'header':header,'card':card,'cta':cta,'passed':header==expected and card==expected and cta==expected})
        result.update({'v7_offers':page.locator('[data-v7-offers]').count(),'v8_offers':page.locator('[data-v8-offers]').count(),'v8_picker':page.locator('.v8-pack-picker').count(),'visible_native_pair_groups':page.locator('[data-v7-group]:visible').count()})
        result['v7_sanity']=result['v7_offers']==1 and result['v8_offers']==0 and result['v8_picker']==0 and result['visible_native_pair_groups']>=2 and all(x['passed'] for x in result['prices'])
        result['only_known_iframe_errors']=all("serviceWorker" in e and "allow-same-origin" in e for e in result['page_errors'])
        (OUT/'v7-sanity.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        browser.close()
    print(json.dumps(result,ensure_ascii=True),flush=True)
    return result['v7_sanity']


def baseline_findings(quick=False):
    """Read-only diagnostic for two findings from the post-simplification suite."""
    result={'errors':[],'cta':[],'blocked_writes':[]}
    url=json.loads((ROOT/'access.private.json').read_text())['v8_preview_url']
    url+=('&' if '?' in url else '?')+'_v8qa='+str(int(time.time()))
    phase='initial'
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':390,'height':844},user_agent=BOT_UA,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                result['blocked_writes'].append(urlparse(req.url).path)
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        def error_seen(error):
            result['errors'].append({'phase':phase,'message':str(error),'stack':re.sub(r'https?://[^\s)]+',lambda m:urlparse(m[0]).netloc+urlparse(m[0]).path,error.stack or '')})
        page.on('pageerror',error_seen)
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('.v8-pack-picker',timeout=30000)
        close_marketing(page)
        phase='ready'
        tier(page,3)
        page.locator('[data-pack-continue]').click()
        page.locator('[data-shared-size="M"]').click()
        result['cta']=page.locator('[data-clx-atc]').evaluate_all('''es=>es.map(e=>({visible:!!e.getClientRects().length,display:getComputedStyle(e).display,style:e.getAttribute('style'),ancestors:(()=>{let a=e,arr=[];while(a&&arr.length<8){arr.push({tag:a.tagName,id:a.id,classes:a.className});a=a.parentElement}return arr})()}))''')
        result['matchingRule']=page.evaluate('''()=>[...document.querySelectorAll('link[rel="stylesheet"]')].map(e=>e.href).filter(s=>s.includes('clx-v8-packs')).map(s=>new URL(s).pathname)''')
        if quick:
            result['passed']=all(not c['visible'] and c['display']=='none' for c in result['cta'])
            result['new_cta_visible']=page.locator('[data-pack-continue]').is_visible()
            result['passed']=result['passed'] and result['new_cta_visible']
            if '--refresh-captures' in sys.argv:
                for width in [320,390,1440]:
                    page.set_viewport_size({'width':width,'height':844 if width<768 else 1000})
                    page.locator('[data-v8-circle]').evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-100)')
                    page.wait_for_timeout(250)
                    style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe,#shopify-preview-bar,shopify-preview-bar{visibility:hidden!important}')
                    page.screenshot(path=str(OUT/f'circle-{width}-membership.png'))
                    style.evaluate('e=>e.remove()')
            (OUT/'cta-fix.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
            print(json.dumps(result,ensure_ascii=True),flush=True)
            browser.close()
            return result['passed']
        for width in [320,390,768,1440]:
            phase='viewport-'+str(width)
            page.set_viewport_size({'width':width,'height':844 if width<768 else 1000})
            for n in [1,2,3]:
                tier(page,n)
                page.locator('[data-edit-pair="0"]').click()
                page.locator('[data-sheet-close]').click()
            page.wait_for_timeout(300)
        phase='settled'
        page.wait_for_timeout(3000)
        (OUT/'baseline-findings.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=True),flush=True)
        browser.close()


def circle_targeted():
    """Read-only targeted membership QA; no subscription/cart/order writes."""
    result={'checks':[],'errors':[],'blocked_writes':[],'captures':[],'measurements':[]}
    url=json.loads((ROOT/'access.private.json').read_text())['v8_preview_url']
    url+=('&' if '?' in url else '?')+'_v8qa='+str(int(time.time()))
    expected_base=[6495,11495,15995]
    expected_member=[5521,9771,13596]
    phase='initial'
    def amount(cents):return '${:.2f}'.format(cents/100)
    def save(): (OUT/'circle-targeted.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    def record(name,ok,detail=None):
        result['checks'].append({'name':name,'passed':bool(ok),'detail':detail})
        save()
        print(('PASS' if ok else 'FAIL')+': '+name,flush=True)
    def capture(page,name,target=None):
        close_marketing(page)
        if target:page.locator(target).evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-100)')
        page.wait_for_timeout(250)
        style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe,#shopify-preview-bar,shopify-preview-bar{visibility:hidden!important}')
        page.screenshot(path=str(OUT/(name+'.png')))
        style.evaluate('e=>e.remove()')
        result['captures'].append(name+'.png')
        save()
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':390,'height':844},user_agent=BOT_UA,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                result['blocked_writes'].append({'phase':phase,'path':urlparse(req.url).path})
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        page.set_default_timeout(12000)
        def error_seen(error):
            result['errors'].append({'phase':phase,'message':str(error),'stack':re.sub(r'https?://[^\s)]+',lambda m:urlparse(m[0]).netloc+urlparse(m[0]).path,error.stack or '')})
        page.on('pageerror',error_seen)
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-circle-toggle]',timeout=30000)
        close_marketing(page)
        record('membership opted out initially',not page.locator('[data-circle-toggle]').is_checked() and not state(page)['membershipSelected'])
        record('membership row directly follows CTA and precedes delivery',page.locator('[data-v8-circle]').evaluate('e=>e.previousElementSibling?.matches("[data-pack-continue]") && e.nextElementSibling?.classList.contains("v8-pack-delivery")'))
        for at,expected in [
            ('2026-11-06T17:00:00Z','2026-12-06'),
            ('2026-11-25T17:00:00Z','2027-01-06'),
            ('2026-11-22T17:00:00Z','2026-12-06'),
            ('2026-11-23T17:00:00Z','2027-01-06'),
            ('2026-11-23T04:30:00Z','2026-12-06'),
            ('2026-12-24T17:00:00Z','2027-02-06')]:
            dated=page.evaluate('at=>window.CelesteV8.pricing(3,true,new Date(at))',at)
            record('trial billing '+at+' -> '+expected,dated.get('firstBillingDate')==expected,dated)
        tier(page,3)
        capture(page,'circle-fresh-six-pair-mobile','.v8-pack-picker')
        page.set_viewport_size({'width':1440,'height':1000})
        capture(page,'circle-fresh-six-pair-desktop','.v8-pack-picker')
        page.set_viewport_size({'width':390,'height':844})
        phase='pricing-toggles'
        for n in [1,2,3]:
            tier(page,n)
            for selected in [False,True]:
                page.locator('[data-circle-toggle]').set_checked(selected)
                s=state(page)
                quote=s['pricing']
                subtotal=expected_member[n-1] if selected else expected_base[n-1]
                today=subtotal
                prefix=f'tier {n} membership {"on" if selected else "off"}'
                record(prefix+': no membership fee charged today',quote['base']==expected_base[n-1] and quote['subtotal']==subtotal and quote.get('membershipFee',0)==0 and quote['today']==today,quote)
                record(prefix+': recurring wallet funding is separate',quote.get('recurringFee')==(1495 if selected else 0),quote)
                title=page.locator('.v8-circle-copy>b').inner_text()
                record(prefix+': headline shows precise available savings',amount(expected_base[n-1]-expected_member[n-1]) in title,title)
                displays={
                    'header':page.locator('[data-v8-price]').inner_text(),
                    'selected_card':page.locator(f'[data-v8-tier="{n}"] .v8-price b').inner_text(),
                    'picker':page.locator('.v8-pack-order strong').inner_text(),
                    'native_cta':page.locator('[data-clx-atc] .clx-atc-price b').inner_text()}
                record(prefix+': all purchase-price surfaces agree',all(x==amount(subtotal) for x in displays.values()),displays)
                card_prices=page.locator('[data-v8-tier] .v8-price b').all_inner_texts()
                record(prefix+': all cards update together',card_prices==[amount(x) for x in (expected_member if selected else expected_base)],card_prices)
                terms=page.locator('.v8-circle-terms').inner_text()
                record(prefix+': trial and recurring fee disclosed',all(v in terms for v in ['$14.95','14-day','$0 today','6th','store credit',quote['firstBillingLabel']]),terms)
                record(prefix+': focus stays on checkbox',page.locator('[data-circle-toggle]').evaluate('e=>e===document.activeElement'))
                before_pairs=s['pairs']
                page.locator('[data-pack]').nth(1).click()
                record(prefix+': preset retains membership',state(page)['membershipSelected']==selected and page.locator('[data-circle-toggle]').is_checked()==selected)
                if not page.locator('.v8-shared-fit').is_visible() and not all(x['size']=='M' for x in state(page)['pairs']):page.locator('[data-pack-continue]').click()
                if page.locator('.v8-shared-fit').is_visible():page.locator('[data-shared-size="M"]').click()
                record(prefix+': shared size retains membership',state(page)['membershipSelected']==selected and page.locator('[data-circle-toggle]').is_checked()==selected)
                other=1 if n==3 else n+1
                tier(page,other)
                record(prefix+': tier change retains membership',state(page)['membershipSelected']==selected and page.locator('[data-circle-toggle]').is_checked()==selected)
                tier(page,n)
        phase='review'
        tier(page,3)
        for selected in [False,True]:
            page.locator('[data-circle-toggle]').set_checked(selected)
            if not all(p['size']=='M' for p in state(page)['pairs']):
                if not page.locator('.v8-shared-fit').is_visible():page.locator('[data-pack-continue]').click()
                page.locator('[data-shared-size="M"]').click()
            before=len(result['blocked_writes'])
            page.locator('[data-pack-continue]').click()
            page.wait_for_timeout(200)
            review=page.locator('.v8-review')
            record('membership '+str(selected)+': draft review opens without cart request',review.evaluate('e=>e.open') and len(result['blocked_writes'])==before)
            txt=review.inner_text()
            if selected:
                record('review separates free trial/current price/recurring wallet credit',all(v in txt for v in ['$135.96','$14.95','$20.39','$0 today','no membership has been started']) and '$150.91' not in txt and '6th' in txt and 'store credit' in txt.lower(),txt)
            else:record('nonmember review contains base bundle and no fee', '$159.95' in txt and 'Celeste Circle membership:' not in txt,txt)
            page.locator('.v8-close').click()
        record('legacy CTA is hidden after duplicate-control fix',not page.locator('[data-clx-atc]').is_visible())
        record('empty legacy delivery and CTA wrappers are hidden',page.locator('.v8-packs-ready .clx-ship>.clx-ship__lab:visible,.v8-packs-ready .clx-atcrow--solo:visible').count()==0)
        phase='responsive'
        for width in [320,390,1440]:
            page.set_viewport_size({'width':width,'height':844 if width<768 else 1000})
            tier(page,3)
            page.locator('[data-pack]').first.click()
            page.locator('[data-circle-toggle]').set_checked(True)
            geometry=page.locator('[data-v8-circle]').evaluate('''e=>{const rect=x=>{const r=x.getBoundingClientRect();return{x:r.x,y:r.y,right:r.right,width:r.width,height:r.height}};return{root:rect(e),copy:rect(e.querySelector('.v8-circle-copy')),price:rect(e.querySelector('.v8-circle-price')),pageWidth:document.documentElement.scrollWidth,viewport:innerWidth,styles:{copy:getComputedStyle(e.querySelector('.v8-circle-copy')).fontSize,price:getComputedStyle(e.querySelector('.v8-circle-price strong')).fontSize}}}''')
            result['measurements'].append({'width':width,**geometry})
            record(str(width)+'px membership row no overlap/overflow',geometry['pageWidth']<=width+1 and geometry['copy']['right']<=geometry['price']['x']+1 and geometry['price']['right']<=geometry['root']['right']+1,geometry)
            headline=page.locator('.v8-circle-copy>b').evaluate('e=>{const r=document.createRange();r.selectNodeContents(e);const b=r.getBoundingClientRect();return{height:b.height,lineHeight:parseFloat(getComputedStyle(e).lineHeight),width:b.width,container:e.getBoundingClientRect().width}}')
            record(str(width)+'px membership headline stays one line',headline['height']<=headline['lineHeight']*1.3 and headline['width']<=headline['container']+1,headline)
            capture(page,f'circle-{width}-membership','[data-v8-circle]')
            capture(page,f'circle-{width}-picker','.v8-pack-picker')
            tier(page,2)
            page.locator('[data-pack]').first.click()
            cards=page.locator('.v8-pair-tile').evaluate_all('es=>es.map(e=>{const r=e.getBoundingClientRect();return{x:r.x,y:r.y,right:r.right,width:r.width,height:r.height}})')
            record(str(width)+'px four pairs stay in one row',len(cards)==4 and max(c['y'] for c in cards)-min(c['y'] for c in cards)<2,cards)
            record(str(width)+'px four-pair row has no overlap or overflow',all(cards[i]['right']<=cards[i+1]['x']+1 for i in range(3)) and cards[-1]['right']<=width+1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),cards)
            capture(page,f'circle-{width}-four-pair','.v8-pack-picker')
        phase='modal'
        page.set_viewport_size({'width':390,'height':844})
        before=state(page)
        page.locator('[data-edit-pair="1"]').click()
        page.locator('[data-more-colours]').click()
        capture(page,'circle-mobile-modal')
        page.locator('[data-sheet-close]').click()
        record('modal cancel keeps membership and bundle unchanged',state(page)==before)
        new_errors=[e for e in result['errors'] if not ('serviceWorker' in e['message'] and 'allow-same-origin' in e['message'])]
        record('no new uncaught errors in membership regression',not new_errors,new_errors)
        result['completed']=True
        save()
        browser.close()
    print(json.dumps({'passed':sum(x['passed'] for x in result['checks']),'failed':[x['name'] for x in result['checks'] if not x['passed']],'report':str(OUT/'circle-targeted.json')}),flush=True)
    return all(x['passed'] for x in result['checks'])


def circle_default_off():
    """Narrow regression for explicit opt-in; never submits a purchase."""
    result={'checks':[],'blocked_writes':[],'captures':[]}
    url=json.loads((ROOT/'access.private.json').read_text())['v8_preview_url']
    url+=('&' if '?' in url else '?')+'_v8qa='+str(int(time.time()))
    def record(name,ok,detail=None):
        result['checks'].append({'name':name,'passed':bool(ok),'detail':detail})
        (OUT/'circle-default-off.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(('PASS' if ok else 'FAIL')+': '+name,flush=True)
    def money(cents):return '${:.2f}'.format(cents/100)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':390,'height':844},user_agent=BOT_UA,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                result['blocked_writes'].append(urlparse(req.url).path)
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-circle-toggle]',timeout=30000)
        close_marketing(page)
        record('fresh load membership is opted out',not page.locator('[data-circle-toggle]').is_checked() and not state(page)['membershipSelected'])
        record('fresh upper cards show base prices',page.locator('[data-v8-tier] .v8-price b').all_inner_texts()==PRICES)
        record('fresh upper membership note is hidden',not page.locator('[data-v8-member-note]').is_visible())
        for n in [1,2,3]:
            tier(page,n)
            for selected in [True,False]:
                page.locator('[data-circle-toggle]').set_checked(selected)
                quote=state(page)['pricing']
                expected=[5521,9771,13596][n-1] if selected else [6495,11495,15995][n-1]
                displays={
                    'header':page.locator('[data-v8-price]').inner_text(),
                    'card':page.locator(f'[data-v8-tier="{n}"] .v8-price b').inner_text(),
                    'picker':page.locator('.v8-pack-order strong').inner_text(),
                    'native':page.locator('[data-clx-atc] .clx-atc-price b').inner_text()}
                record(f'tier {n} opt {"in" if selected else "out"}: prices and no fee today',all(v==money(expected) for v in displays.values()) and quote['subtotal']==expected and quote['today']==expected and quote['membershipFee']==0 and quote['recurringFee']==(1495 if selected else 0),displays)
                record(f'tier {n} opt {"in" if selected else "out"}: upper note reflects choice',page.locator('[data-v8-member-note]').is_visible()==selected)
            record(f'tier {n}: unchecked membership still presents extra savings',page.locator('.v8-circle-price strong').inner_text()==money([5521,9771,13596][n-1]))
        # Fresh reload restores the explicitly opted-out default, even after opt-in.
        page.locator('[data-circle-toggle]').check()
        page.reload(wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-circle-toggle]',timeout=30000)
        close_marketing(page)
        record('reload starts opted out again',not page.locator('[data-circle-toggle]').is_checked() and not state(page)['membershipSelected'])
        record('reload prices return to base ladder',page.locator('[data-v8-tier] .v8-price b').all_inner_texts()==PRICES)
        for n in [2,3]:
            tier(page,n)
            page.locator('.v8-pack-picker').evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-100)')
            page.wait_for_timeout(250)
            style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe,#shopify-preview-bar,shopify-preview-bar{visibility:hidden!important}')
            filename=f'circle-default-off-{n*2}-pairs.png'
            page.screenshot(path=str(OUT/filename))
            result['captures'].append(filename)
            style.evaluate('e=>e.remove()')
        result['completed']=True
        (OUT/'circle-default-off.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        browser.close()
    print(json.dumps({'passed':sum(r['passed'] for r in result['checks']),'failed':[r['name'] for r in result['checks'] if not r['passed']]}),flush=True)
    return all(r['passed'] for r in result['checks'])


if __name__=='__main__' and '--v7-sanity' in sys.argv:
    sys.exit(0 if v7_sanity() else 1)

if __name__=='__main__' and '--baseline-findings' in sys.argv:
    baseline_findings()
    sys.exit(0)

if __name__=='__main__' and '--cta-only' in sys.argv:
    sys.exit(0 if baseline_findings(quick=True) else 1)

if __name__=='__main__' and '--circle-targeted' in sys.argv:
    sys.exit(0 if circle_targeted() else 1)

if __name__=='__main__' and '--circle-default-off' in sys.argv:
    sys.exit(0 if circle_default_off() else 1)

if __name__=='__main__' and ('--diagnose' in sys.argv or '--targeted' in sys.argv):
    diagnose(targeted='--targeted' in sys.argv)
    sys.exit(0)

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        REPORT['fatal_error'] = type(error).__name__ + ': ' + str(error).split('Call log:')[0][:700]
        persist()
        print('STOP: '+REPORT['fatal_error'],flush=True)
        sys.exit(1)
    failed=[x['name'] for x in REPORT['checks'] if not x['passed']]
    print(json.dumps({'passed':len(REPORT['checks'])-len(failed),'failed':failed,'blocked_cart_writes':len(REPORT['blocked_writes']),'report':str(OUT/'results.json')},ensure_ascii=True),flush=True)
    sys.exit(1 if failed else 0)
