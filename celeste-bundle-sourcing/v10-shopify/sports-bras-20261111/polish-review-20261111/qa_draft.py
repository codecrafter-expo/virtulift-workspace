"""Sparse real-draft QA: one isolated bot cart, two viewport screenshots, no order.

Run only after parent confirms draft deployment. A storefront HTTP429 stops all
further requests, including cleanup; the isolated browser context is discarded.
Product additions occur once through actual PDP/cart UI, never fabricated items.
"""
import argparse
import importlib.util
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / 'qa-draft'
spec = importlib.util.spec_from_file_location('protection_draft_qa', ROOT / 'protection-review/qa_shopify.py')
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
BRA_PID = 8065744306227


def snapshot(page):
    value = support.snapshot(page)
    value.update(page.evaluate('''() => {
      const style = selector => getComputedStyle(document.querySelector(selector));
      const rect = el => {let r=el.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height,bottom:r.bottom};};
      const leg=document.querySelector('.sb-line:not(.sb-line--bra) .sb-line__img');
      return {totalFont:style('[data-sb-total]').fontSize,totalWeight:style('[data-sb-total]').fontWeight,
        compareFont:style('[data-sb-compare]').fontSize,compareWeight:style('[data-sb-compare]').fontWeight,
        saved:document.querySelector('[data-sb-saved]').textContent,
        legTitles:[...document.querySelectorAll('.sb-line:not(.sb-line--bra) .sb-line__t')].map(e=>e.textContent),
        braTitles:[...document.querySelectorAll('.sb-line--bra .sb-line__t')].map(e=>e.textContent),
        braImages:[...document.querySelectorAll('.sb-line--bra .sb-line__img')].map(e=>({src:e.currentSrc,loaded:e.complete&&e.naturalWidth>0,rect:rect(e),leg:rect(leg),fit:getComputedStyle(e).objectFit})),
        header:rect(document.querySelector('.sb-cart__head')),
        body:rect(document.querySelector('.sb-cart__scroll'))};
    }'''))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deployed', action='store_true')
    parser.add_argument('--channel', default='msedge')
    args = parser.parse_args()
    if not args.deployed:
        parser.error('Parent must confirm deployment before passing --deployed.')
    OUT.mkdir(parents=True, exist_ok=True)
    result = {'realShopify': True, 'simulated': False, 'passed': False,
              'status': 'running', 'themeId': support.THEME_ID, 'orderPlaced': False,
              'themeMutated': False, 'viewports': []}
    log = {'rateLimited': False, 'responses': [], 'pageErrors': [], 'checkoutBlocked': []}
    context = page = browser = None
    try:
        with sync_playwright() as p:
            print('Launching isolated CelesteQAbot draft browser', flush=True)
            browser = p.chromium.launch(channel=args.channel, headless=True, timeout=30000)
            context = browser.new_context(viewport={'width':393,'height':852},
                user_agent=support.UA,is_mobile=True,has_touch=True,service_workers='block')
            page = context.new_page()
            page.set_default_timeout(20000)

            def observe(response):
                u = urlparse(response.url)
                if u.hostname in ('celestelamour.com','5k20rb-1r.myshopify.com'):
                    if response.status == 429:
                        log['rateLimited'] = True
                    if u.path.startswith('/cart') or response.status >= 400:
                        log['responses'].append({'path':u.path,'status':response.status,'method':response.request.method})

            def prevent_checkout(route):
                u = urlparse(route.request.url)
                if re.search(r'/(checkouts?|wallets)(/|$)',u.path) and (
                        route.request.is_navigation_request() or route.request.method not in ('GET','HEAD')):
                    log['checkoutBlocked'].append(u.path)
                    route.abort()
                elif log['rateLimited'] and u.hostname in ('celestelamour.com','5k20rb-1r.myshopify.com'):
                    route.abort()
                else:
                    route.continue_()

            context.route('**/*', prevent_checkout)
            page.on('response', observe)
            page.on('pageerror',lambda e:log['pageErrors'].append(str(e)))
            try:
                print('Opening confirmed unpublished theme once', flush=True)
                response = page.goto(support.DEFAULT_URL,wait_until='domcontentloaded',timeout=60000)
                support.guard(log)
                assert response and response.ok, 'Draft PDP did not load'
                theme = page.evaluate('window.Shopify.theme')
                result['theme'] = theme
                assert int(theme['id']) == support.THEME_ID and theme.get('role') != 'main'
                page.wait_for_selector('[data-clx-atc]')
                for selector in ['#shopify-pc__banner__btn-decline:visible',
                                 '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
                    page.add_locator_handler(page.locator(selector).first,
                        lambda loc:loc.evaluate('(element)=>element.click()'))
                config = page.locator('[data-sb-cart-config]').evaluate('(e)=>JSON.parse(e.textContent)')
                assert config['protection']['variantId'] == support.PROTECTION_VARIANT_ID
                assert config['protection']['price'] == 299 and config['protection']['available']
                bra = config['upsell']['braPack']
                assert len(bra['packs']) == 13
                assert sum(len(p['variants']) for p in bra['packs']) == 52
                print('Adding genuine four-legging offer through PDP UI once', flush=True)
                support.add_leggings(page,log)
                # Actual V10 deliberately opens the full cart after its initial
                # drawer paint. Wait for that navigation before reading totals.
                page.wait_for_url(re.compile(r'/cart(?:\?|$)'),wait_until='domcontentloaded')
                support.guard(log)
                assert int(page.evaluate('window.Shopify.theme.id')) == support.THEME_ID
                support.wait_cart_ui(page,'[data-sb-protection-toggle]',True,11794,log)
                initial = support.native_cart(page,log)
                support.assert_native_state(initial,True,11794)
                result['leggingsAdded'] = support.compact_cart(initial)

                print('Adding one real supplier sports-bra pack through cart UI once',flush=True)
                page.locator('.sb-up--bras').wait_for(state='visible')
                options = page.locator('[data-sb-bra-pack] option').evaluate_all('(els)=>els.map(e=>e.value)')
                assert 1 <= len(options) <= 3
                candidates = [pack for pack in bra['packs'] if pack['id'] in options and any(
                    v['size']=='M' and v['available'] for v in pack['variants'])]
                assert candidates, 'No displayed supplier pack has size M available'
                chosen = next((pack for pack in candidates if set(pack['colors'])=={'Black','Blue','Green'}),candidates[0])
                page.locator('[data-sb-bra-pack]').select_option(chosen['id'])
                page.locator('[data-sb-bra-size]').select_option('M')
                expected_variant = next(v for v in chosen['variants'] if v['size']=='M' and v['available'])
                with page.expect_response(lambda r:'/cart/add.js' in r.url and r.request.method=='POST') as added:
                    page.locator('[data-sb-add-bra]').click()
                support.guard(log)
                assert added.value.status == 200, f'Bra add returned{added.value.status}; not retrying'
                page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===3')
                support.wait_cart_ui(page,'[data-sb-protection-toggle]',True,15789,log)
                packed = support.native_cart(page,log)
                support.assert_native_state(packed,True,15789)
                native_bras = [i for i in packed['items'] if i['product_id']==BRA_PID]
                assert len(native_bras)==1 and native_bras[0]['quantity']==1
                assert native_bras[0]['variant_id']==expected_variant['id']
                assert native_bras[0]['final_line_price']==3995
                result['braPackAdded']={'pack':chosen['id'],'variant':expected_variant['id'],'cart':support.compact_cart(packed)}

                for width,height in [(393,852),(430,932)]:
                    support.guard(log)
                    page.set_viewport_size({'width':width,'height':height})
                    page.locator('.sb-line--bra').last.scroll_into_view_if_needed()
                    page.wait_for_function('Array.from(document.querySelectorAll(".sb-line--bra .sb-line__img")).every(i=>i.complete&&i.naturalWidth>0)')
                    view = snapshot(page)
                    assert view['totalFont']==view['compareFont']=='15px'
                    assert view['totalWeight']=='600' and view['compareWeight']=='400'
                    assert view['legTitles']==['UltraSculpt™ Leggings']*4
                    assert view['braTitles']==['UltraSculpt™ Sports Bras']*3
                    assert not view['panelOverflow'] and not view['footerOverflow']
                    assert view['checkoutText']=='Checkout Securely' and not view['checkoutDisabled']
                    assert all(im['loaded'] and im['fit']=='cover' and im['rect']['width']==im['rect']['height']==im['leg']['width'] for im in view['braImages'])
                    result['viewports'].append(view)
                    page.screenshot(path=str(OUT/f'cart-{width}.png'))
                    page.locator('[data-sb-protection-info]').click()
                    page.screenshot(path=str(OUT/f'protection-details-{width}.png'))
                    page.locator('[data-sb-protection-info]').click()

                print('Checking native opt-out persistence with one reload',flush=True)
                support.set_protection(page,'[data-sb-protection-toggle]',False,log)
                support.wait_cart_ui(page,'[data-sb-protection-toggle]',False,15490,log)
                off = support.native_cart(page,log)
                support.assert_native_state(off,False,15490)
                result['optedOut']=support.compact_cart(off)
                page.reload(wait_until='domcontentloaded',timeout=60000)
                support.guard(log)
                assert int(page.evaluate('window.Shopify.theme.id'))==support.THEME_ID
                page.wait_for_function('!!window.SBCart')
                page.evaluate('window.SBCart.open()')
                support.wait_cart_ui(page,'[data-sb-protection-toggle]',False,15490,log)
                reloaded = support.native_cart(page,log)
                support.assert_native_state(reloaded,False,15490)
                result['optOutPersistsReload']=True

                print('Removing all three visual bras through one group removal',flush=True)
                page.locator('.sb-line--bra .sb-line__rm').nth(1).click()
                page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===0')
                support.wait_cart_ui(page,'[data-sb-protection-toggle]',False,11495,log)
                remaining = support.native_cart(page,log)
                support.assert_native_state(remaining,False,11495)
                assert not any(i['product_id']==BRA_PID for i in remaining['items'])
                result['groupRemoval']=support.compact_cart(remaining)
                assert not log['checkoutBlocked']
                support.guard(log)
                result.update(passed=True,status='passed')
            except Exception as error:
                result.update(status='blocked' if log['rateLimited'] else 'failed',error=str(error))
                try:page.screenshot(path=str(OUT/'failure.png'))
                except Exception:pass
            finally:
                if log['rateLimited']:
                    result['cleanupSkipped']='HTTP429: stopped requests and discarded isolated context.'
                else:
                    try:
                        clear=support.native_request(page,'cart/clear.js','POST',log)
                        result['cleanupStatus']=clear['status']
                        result['cleanupEmpty']=bool(clear['ok'] and clear['data'].get('item_count')==0)
                    except Exception as error:
                        result['cleanupError']=str(error)
                    if not result.get('cleanupEmpty'):
                        result.update(passed=False,status='failed')
                context.close()
                browser.close()
    except Exception as error:
        result.update(status='blocked',error=str(error))
    finally:
        result['network']=log
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({key:result.get(key) for key in ['passed','status','error','cleanupEmpty','cleanupSkipped']},indent=2),flush=True)
    raise SystemExit(0 if result['passed'] else 1)


if __name__=='__main__':
    main()
