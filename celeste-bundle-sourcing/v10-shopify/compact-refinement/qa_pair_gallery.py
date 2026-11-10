"""Bot-labelled read-only checks for isolated V10 bundle photo carousels."""
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import sys
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
from qa_refinement import UA, main_gallery, dismiss

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa'
BLACK = 'clx-v8-black-walking-reference.png'
R = {'checks': [], 'blocked_writes': [], 'untagged_requests': [], 'errors': []}

def check(name, success, detail=None):
    R['checks'].append({'name': name, 'passed': bool(success), 'detail': detail})
    print(('PASS: ' if success else 'FAIL: ') + name, flush=True)

def wait_slide(page, strip, number):
    page.wait_for_function('(a)=>document.querySelector(a.selector)?.dataset.v10PairImage===String(a.number)',
        arg={'selector': strip, 'number': number}, timeout=6000)
    page.wait_for_timeout(200)

def main():
    OUT.mkdir(exist_ok=True)
    access = json.loads((ROOT.parent/'access.private.json').read_text(encoding='utf-8-sig'))
    url = access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        for mobile in ((True,) if '--swipe-only' in sys.argv else (True, False)):
            width = 393 if mobile else 1440
            context = browser.new_context(viewport={'width': width, 'height': 900}, user_agent=UA,
                has_touch=mobile, is_mobile=mobile, service_workers='block')
            def guard(route):
                req = route.request
                parsed = urlparse(req.url)
                if parsed.hostname in ('celestelamour.com','5k20rb-1r.myshopify.com') and 'CelesteQAbot' not in req.headers.get('user-agent',''):
                    R['untagged_requests'].append(parsed.path)
                forbidden = re.search(r'/cart(?:[/.]|$)',parsed.path) and req.method not in ('GET','HEAD','OPTIONS')
                forbidden = forbidden or (re.search(r'/checkouts?(?:[/.]|$)',parsed.path) and (req.resource_type=='document' or req.method not in ('GET','HEAD','OPTIONS')))
                if forbidden:
                    R['blocked_writes'].append({'method':req.method,'path':parsed.path})
                    route.abort('blockedbyclient')
                else:
                    route.continue_()
            context.route('**/*', guard)
            context.route('**/shop.app/**', lambda r:r.abort())
            page = context.new_page()
            page.on('pageerror', lambda e:R['errors'].append(str(e)))
            page.goto(url, wait_until='domcontentloaded', timeout=90000)
            page.wait_for_selector('[data-v10-preset]', timeout=45000)
            page.wait_for_timeout(2500)
            dismiss(page)
            # Dismiss late-opening promo/cookie layers during read-only component QA.
            page.add_locator_handler(page.locator('[data-clc-modal][data-open="true"] [data-clc-close]').first, lambda loc: loc.evaluate('(e)=>e.click()'))
            page.add_locator_handler(page.locator('#shopify-pc__banner__btn-decline:visible'), lambda loc: loc.evaluate('(e)=>e.click()'))
            for tier in ((3,) if '--swipe-only' in sys.argv else (1,2,3)):
                page.locator(f'label.v10-offer-option:has(input[value="{tier}"])').click()
                page.wait_for_timeout(200)
                # The native all-black preset selects known Black in every active card.
                page.locator('button[data-v10-preset]', has_text='All Black').click()
                page.wait_for_timeout(300)
                strips = page.locator('[data-v10-group]:visible [data-clx-strip]')
                check(f'{width}px tier {tier}: each Black card starts with approved square walking pose',
                      strips.count()==tier*2 and all(BLACK in s.locator('img').first.get_attribute('src') for s in strips.all()))
                arrows = page.locator('[data-v10-group]:visible [data-v10-pair-arrow]')
                check(f'{width}px tier {tier}: exactly two visible arrows per pair', arrows.count()==tier*4 and all(x.is_visible() for x in arrows.all()))
                for role in ([] if '--swipe-only' in sys.argv else ['paid','free','paid2','free2','paid3','free3'][:tier*2]):
                    selector = f'[data-clx-strip="{role}"]'
                    strip = page.locator(selector)
                    stage = strip.locator('..')
                    gallery_before = main_gallery(page)
                    other_before = strips.evaluate_all('es=>es.map(e=>[e.dataset.clxStrip,e.scrollLeft])')
                    stage.locator('[data-v10-pair-arrow="next"]').click()
                    wait_slide(page, selector, 2)
                    check(f'{width}px tier {tier} {role}: next arrow shows photo 2', strip.get_attribute('data-v10-pair-image')=='2')
                    check(f'{width}px tier {tier} {role}: main gallery untouched by arrows', main_gallery(page)==gallery_before)
                    other_after = strips.evaluate_all('es=>es.map(e=>[e.dataset.clxStrip,e.scrollLeft])')
                    check(f'{width}px tier {tier} {role}: other pair positions unchanged',
                          all(a[0]==b[0] and (a[0]==role or abs(a[1]-b[1])<2) for a,b in zip(other_before,other_after)))
                    stage.locator('[data-v10-pair-arrow="previous"]').click()
                    wait_slide(page, selector, 1)
                check(f'{width}px tier {tier}: no document horizontal overflow',
                      page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
            # Real Chromium touch gesture, rather than synthesizing a scroll event.
            strip = page.locator('[data-clx-strip="paid"]')
            strip.evaluate('(e)=>scrollTo(0,e.getBoundingClientRect().top+scrollY-170)')
            page.wait_for_timeout(250)
            if mobile:
                box=strip.bounding_box()
                cdp=context.new_cdp_session(page)
                sx=box['x']+box['width']*.83
                ex=box['x']+box['width']*.17
                # Start on the photograph below the centered arrow hit targets.
                y=box['y']+box['height']*.72
                before=main_gallery(page)
                for reverse in (False,True):
                    a,b=(ex,sx) if reverse else (sx,ex)
                    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':a,'y':y}]})
                    for step in range(1,9):
                        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':a+(b-a)*step/8,'y':y}]})
                        page.wait_for_timeout(25)
                    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
                    page.wait_for_timeout(800)
                    swipe_state=strip.evaluate('e=>({left:e.scrollLeft,width:e.clientWidth,index:e.dataset.v10PairImage,touchAction:getComputedStyle(e).touchAction})')
                    R.setdefault('swipes',[]).append({'reverse':reverse,'state':swipe_state})
                    page.screenshot(path=str(OUT/('swipe-right.png' if reverse else 'swipe-left.png')))
                    wait_slide(page,'[data-clx-strip="paid"]',1 if reverse else 2)
                check('Mobile touch swipes left and right navigate photos', strip.get_attribute('data-v10-pair-image')=='1')
                check('Mobile touch swipes leave main gallery unchanged', main_gallery(page)==before)
                cdp.detach()
            else:
                strip.focus()
                page.keyboard.press('ArrowRight')
                wait_slide(page,'[data-clx-strip="paid"]',2)
                page.keyboard.press('ArrowLeft')
                wait_slide(page,'[data-clx-strip="paid"]',1)
                check('Desktop focused pair supports arrow keys',strip.get_attribute('data-v10-pair-image')=='1')
            # Switching colours resets only that pair, and returning to black keeps the approved first photo.
            page.locator('[data-clx-card="free"][data-clx-colour="Carbon"]').click()
            check(f'{width}px: other colour retains its own first photo', BLACK not in page.locator('[data-clx-strip="free"] img').first.get_attribute('src'))
            page.locator('[data-clx-card="free"][data-clx-colour="Black"]').click()
            check(f'{width}px: returning to Black restores walking pose at first photo',BLACK in page.locator('[data-clx-strip="free"] img').first.get_attribute('src'))
            broken=page.locator('[data-v10-group]:visible [data-clx-strip] img:first-child').evaluate_all('es=>es.filter(e=>!e.complete||!e.naturalWidth).map(e=>e.src)')
            check(f'{width}px: visible first photos loaded',not broken,broken)
            page.locator('[data-v10-select-offer]').evaluate('(e)=>scrollTo(0,e.getBoundingClientRect().top+scrollY-105)')
            page.wait_for_timeout(250)
            page.screenshot(path=str(OUT/f'pair-gallery-{width}.png'))
            context.close()
        browser.close()
        check('Every Celeste request tagged as QA bot',not R['untagged_requests'])
        check('No cart add or checkout attempted',not [r for r in R['blocked_writes'] if r['path']!='/cart/update.js'])

if __name__=='__main__':
    try:
        main()
    except Exception as e:
        R['fatal_error']=re.sub(r'https?://[^\s]+','[URL omitted]',str(e))
        print(R['fatal_error'],flush=True)
    finally:
        (OUT/'pair-gallery-results.json').write_text(json.dumps(R,indent=2),encoding='utf-8')
        summary={'passed':sum(x['passed'] for x in R['checks']),'failed':[x['name'] for x in R['checks'] if not x['passed']],
            'fatal_error':R.get('fatal_error'),'purchase_writes_sent':0,'blocked_writes':R['blocked_writes']}
        (ROOT/'pair-gallery-qa-summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8',newline='\n')
        print(json.dumps(summary),flush=True)
    if summary['failed'] or summary['fatal_error']:raise SystemExit(1)
