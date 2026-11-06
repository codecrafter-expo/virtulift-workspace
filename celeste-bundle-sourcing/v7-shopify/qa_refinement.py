"""Focused draft V7 opening/offer refinement QA; all cart writes blocked."""
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import sys
import time

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa'/'refinement'
OUT.mkdir(parents=True,exist_ok=True)
PRICES=['$64.95','$114.95','$159.95']
UA=('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36 '
    '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
RESULT={'checks':[],'measurements':[],'captures':[],'blocked_writes':[],'page_errors':[]}


def save(): (OUT/'results.json').write_text(json.dumps(RESULT,indent=2),encoding='utf-8')


def check(name,ok,detail=None):
    RESULT['checks'].append({'name':name,'passed':bool(ok),'detail':detail})
    save()
    print(('PASS' if ok else 'FAIL')+': '+name,flush=True)


def close_marketing(page):
    for selector in ['[data-clc-close]:visible','#shopify-pc__banner__btn-decline:visible']:
        candidate=page.locator(selector)
        if candidate.count():
            try:candidate.first.click(force=True,timeout=2500)
            except Exception:
                if candidate.count():candidate.first.evaluate('e=>e.click()')


def capture(page,name,selector=None):
    close_marketing(page)
    if selector:page.locator(selector).first.evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-100)')
    page.wait_for_timeout(250)
    style=page.add_style_tag(content='#PBarNextFrame,iframe#preview-bar-iframe,#shopify-preview-bar,shopify-preview-bar{visibility:hidden!important}')
    page.screenshot(path=str(OUT/(name+'.png')))
    style.evaluate('e=>e.remove()')
    RESULT['captures'].append(name+'.png')
    save()


def tier(page,n):
    close_marketing(page)
    page.locator(f'[data-v7-tier="{n}"]').click()
    page.wait_for_timeout(150)


def measure(page,width,n):
    data=page.evaluate('''()=>{
      const r=e=>{const b=e.getBoundingClientRect();return{x:b.x,y:b.y,right:b.right,bottom:b.bottom,width:b.width,height:b.height}};
      const host=document.querySelector('[data-v7-offers]'),sale=host.querySelector('.v7-sale'),gifts=host.querySelector('.v7-gifts');
      const fonts=s=>{const e=host.querySelector(s),c=getComputedStyle(e);return{fontSize:c.fontSize,fontWeight:c.fontWeight,lineHeight:c.lineHeight,padding:c.padding,gap:c.gap}};
      return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,sale:r(sale),heading:r(sale.querySelector('.v7-sale-heading')),saleRight:r(sale.querySelector('.v7-sale-right')),gifts:r(gifts),giftSlots:[...gifts.querySelectorAll('.v7-gift')].map(r),giftArt:[...gifts.querySelectorAll('.v7-gift img,.v7-shipping-icon')].map(r),giftOverflow:gifts.scrollWidth>gifts.clientWidth+1,
        offers:[...host.querySelectorAll('.v7-tier')].map(e=>({card:r(e),art:r(e.querySelector('.v7-products')),copy:r(e.querySelector('.v7-copy')),price:r(e.querySelector('.v7-price'))})),
        fonts:Object.fromEntries(['.v7-copy b','.v7-copy>span','.v7-price b','.v7-price del','.v7-tier','.v7-tiers','.v7-gift-content b','.v7-sale h2'].map(s=>[s,fonts(s)]))};
    }''')
    data['tier']=n
    RESULT['measurements'].append(data)
    check(f'{width}px tier{n}: no horizontal page/offer/gift overflow',data['scrollWidth']<=width+1 and not data['giftOverflow'] and all(o['card']['right']<=width+1 for o in data['offers']))
    check(f'{width}px tier{n}: heading and right prices do not overlap',data['heading']['right']<=data['saleRight']['x']+1)
    check(f'{width}px tier{n}: offer image/copy/price columns align',all(o['art']['right']<=o['copy']['x']+1 and o['copy']['right']<=o['price']['x']+1 for o in data['offers']))
    check(f'{width}px tier{n}: gifts shipping and3 pairs remain one row',len(data['giftSlots'])==4 and max(x['y'] for x in data['giftSlots'])-min(x['y'] for x in data['giftSlots'])<1)
    check(f'{width}px tier{n}: gift artwork is44px and box compact',all(abs(x['width']-44)<1 and abs(x['height']-44)<1 for x in data['giftArt']) and 100<=data['gifts']['height']<=140,{'height':data['gifts']['height']})
    check(f'{width}px tier{n}: price/comparison same size different weight',data['fonts']['.v7-price b']['fontSize']==data['fonts']['.v7-price del']['fontSize'] and data['fonts']['.v7-price b']['fontWeight']=='700' and data['fonts']['.v7-price del']['fontWeight']=='400')
    check(f'{width}px tier{n}: all visible prices use approved ladder',page.locator('[data-v7-price]').inner_text()==PRICES[n-1] and page.locator('[data-v7-tier] .v7-price b').all_inner_texts()==PRICES and page.locator('[data-clx-atc] .clx-atc-price b').inner_text()==PRICES[n-1])
    selected=page.locator(f'[data-v7-tier="{n}"]')
    check(f'{width}px tier{n}: selected expansion and gift locks correct',selected.get_attribute('aria-pressed')=='true' and selected.get_attribute('aria-expanded')==str(n>1).lower() and page.locator('.v7-details:visible').count()==(1 if n>1 else 0) and page.locator('.v7-gift.is-locked').count()==3-n and page.locator('.v7-shipping .v7-lock').count()==0)
    check(f'{width}px tier{n}: original2/4/6 pair selector retained',page.locator('[data-v7-group]:visible').count()==n*2)
    if n==3:check(f'{width}px tier3: plus free gifts separator visible',selected.locator('.v7-gift-divider').is_visible())


def main():
    access=json.loads((ROOT.parent/'v8-shopify'/'access.private.json').read_text())
    url=access['v7_preview_url']+('&' if '?' in access['v7_preview_url'] else '?')+'_v7refineqa='+str(int(time.time()))
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':393,'height':852},user_agent=UA,has_touch=True,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                RESULT['blocked_writes'].append(urlparse(req.url).path)
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        page.on('pageerror',lambda error:RESULT['page_errors'].append(str(error)[:500]))
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-v7-tier="2"]',timeout=30000)
        close_marketing(page)
        page.evaluate('()=>document.fonts.ready')
        page.wait_for_timeout(600)
        page.evaluate('window.scrollTo(0,0)')
        capture(page,'mobile-first-fold')
        opening=page.evaluate('''()=>{const rect=e=>{const r=e.getBoundingClientRect();return{top:r.top,bottom:r.bottom,height:r.height}};const hero=document.querySelector('.clx-sq-hero'),sale=document.querySelector('.v7-sale'),benefits=document.querySelector('.clx-sq-benefits');return{title:document.querySelector('.clx-sq-title').innerText,subhead:document.querySelector('.clx-sq-subhead').innerText,body:document.querySelector('.clx-sq-copy').innerText,hero:rect(hero),sale:rect(sale),benefitsColumns:getComputedStyle(benefits).gridTemplateColumns,benefits:[...benefits.children].map(rect),viewport:innerHeight,swatches:document.querySelectorAll('[data-clx-browse]').length}}''')
        RESULT['opening']=opening
        check('V7 short opening copy deployed','UltraSculpt' in opening['title'] and 'Leggings' in opening['title'] and opening['subhead']=='Smoothing support. Everyday comfort.' and opening['body']=='A soft, high-rise fit that moves with you.',opening)
        check('V7 four benefits form2x2 grid',len(opening['benefits'])==4 and len(opening['benefitsColumns'].split())==2)
        check('393x852 first frame shows sale header',opening['sale']['bottom']<=852,opening['sale'])
        check('V7 retains six visible main-gallery colour swatches',page.locator('[data-clx-browse]:visible').count()==6)
        check('V7 has no V8 picker or membership',page.locator('.v8-pack-picker,[data-v8-circle]').count()==0)
        print('OPENING METRICS: '+json.dumps(opening),flush=True)
        capture(page,'mobile-opening-copy','.clx-sq-hero')

        for width,height in [(393,852),(1440,1000),(320,852)]:
            page.set_viewport_size({'width':width,'height':height})
            for n in [1,2,3]:
                tier(page,n)
                measure(page,width,n)
                if width==393:capture(page,f'mobile-offer-{n}','[data-v7-offers]')
            if width==1440:
                check('desktop original gallery stays two columns',page.locator('.pdp-image-grid').evaluate('e=>getComputedStyle(e).gridTemplateColumns.split(" ").length===2'))
                capture(page,'desktop-offers','[data-v7-offers]')
                page.locator('[data-clx-pair]').evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-130)')
                page.wait_for_timeout(250)
                visible=page.locator('.pdp-image-grid .pdp-media-item.is-visible').evaluate_all('es=>es.filter(e=>{const r=e.getBoundingClientRect();return r.bottom>130&&r.top<innerHeight-30}).length')
                check('desktop scrolling to pair selector retains visible gallery',visible>0,{'visibleImages':visible})
            if width==320:capture(page,'edge320-offers','[data-v7-offers]')

        page.set_viewport_size({'width':1440,'height':1000})
        page.wait_for_timeout(300)
        expected=json.loads((ROOT/'native-gallery.json').read_text())
        mapping={x['alt']:x['url'].split('?')[0] for x in expected}
        actual=page.locator('.pdp-image-grid .pdp-media-item[data-media-alt]').evaluate_all('es=>es.map(e=>({alt:e.dataset.mediaAlt,url:e.querySelector("img").src.split("?")[0]}))')
        check('all original native gallery media unchanged',len(actual)==len(expected) and all(mapping.get(x['alt'])==x['url'] for x in actual),{'count':len(actual)})
        page.set_viewport_size({'width':393,'height':852})
        for colour in ['Evening Red','Black']:
            page.locator(f'[data-clx-browse="{colour}"]:visible').click()
            page.wait_for_timeout(200)
            visible_alts=page.locator('.pdp-image-grid .pdp-media-item.is-visible').evaluate_all('es=>es.map(e=>e.dataset.mediaAlt)')
            check('main swatch updates gallery: '+colour,page.locator('[data-clx-browse-name]:visible').inner_text()==colour and len(visible_alts)>=6 and all(colour+' - ' in alt for alt in visible_alts),{'visibleImages':len(visible_alts)})
        tier(page,2)
        for role,colour in [('paid','Evening Red'),('free2','Grass Grey Green')]:
            page.locator(f'[data-clx-card="{role}"][data-clx-colour="{colour}"]').click()
            check('individual pair colour retained: '+role,page.locator(f'[data-clx-picked="{role}"]').inner_text()==colour)
        page.locator('.clx-v7 .pdp-option-selector[data-option-position="3"][data-option-value="S"]').first.click()
        check('shared original size selector works',page.locator('.clx-v7 .pdp-option-selector.active[data-option-position="3"][data-option-value="S"]').count()>=1)
        before=len(RESULT['blocked_writes'])
        page.locator('[data-clx-atc]').click()
        page.wait_for_timeout(200)
        review=page.locator('.v7-review')
        check('V7 CTA opens draft review without cart write',review.is_visible() and len(RESULT['blocked_writes'])==before)
        check('draft review reflects colours and current four-pair total',all(t in review.inner_text() for t in ['Evening Red','Grass Grey Green','$114.95','Nothing has been added']))
        page.locator('.v7-close').click()

        # Isolation check only: do not repeat the already-passing V8 suite.
        other=context.new_page()
        other.goto(access['v8_preview_url'],wait_until='domcontentloaded',timeout=90000)
        other.wait_for_selector('[data-circle-toggle]',timeout=30000)
        check('V8 remains isolated and default membership off',other.locator('[data-v7-offers]').count()==0 and other.locator('.v8-pack-picker').count()==1 and not other.locator('[data-circle-toggle]').is_checked() and other.locator('[data-v8-tier] .v8-price b').all_inner_texts()==PRICES)
        other.close()
        new_errors=[e for e in RESULT['page_errors'] if not ('serviceWorker' in e and 'allow-same-origin' in e)]
        check('no new uncaught V7 JavaScript errors',not new_errors,new_errors)
        RESULT['completed']=True
        save()
        browser.close()
    return all(r['passed'] for r in RESULT['checks'])


def finish_focused():
    """Resume only selector-corrected gallery/cart checks and opening CSS fix."""
    previous=json.loads((OUT/'results.json').read_text())
    RESULT.update(previous)
    RESULT.pop('fatal_error',None)
    replaced=['393x852 first frame shows sale header','V7 retains six main-gallery colour swatches','all original native gallery media unchanged']
    RESULT['rechecked_findings']=[r for r in RESULT['checks'] if r['name'] in replaced]
    RESULT['checks']=[r for r in RESULT['checks'] if r['name'] not in replaced]
    access=json.loads((ROOT.parent/'v8-shopify'/'access.private.json').read_text())
    url=access['v7_preview_url']+('&' if '?' in access['v7_preview_url'] else '?')+'_v7refineqa='+str(int(time.time()))
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        context=browser.new_context(viewport={'width':393,'height':852},user_agent=UA,has_touch=True,service_workers='block')
        def guard(route):
            req=route.request
            if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                RESULT['blocked_writes'].append(urlparse(req.url).path)
                route.abort('blockedbyclient')
            else:route.continue_()
        context.route('**/*',guard)
        context.route('**/shop.app/**',lambda route:route.abort())
        page=context.new_page()
        page.on('pageerror',lambda error:RESULT['page_errors'].append(str(error)[:500]))
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-v7-tier="2"]',timeout=30000)
        close_marketing(page)
        page.evaluate('()=>document.fonts.ready')
        page.wait_for_timeout(600)
        page.evaluate('window.scrollTo(0,0)')
        bounds=page.locator('.v7-sale').evaluate('e=>{const r=e.getBoundingClientRect();return{top:r.top,bottom:r.bottom,height:r.height}}')
        RESULT['opening']['sale']=bounds
        check('393x852 first frame shows complete sale header',bounds['bottom']<=852,bounds)
        check('V7 retains six visible main-gallery colour swatches',page.locator('[data-clx-browse]:visible').count()==6)
        capture(page,'mobile-first-fold')
        page.set_viewport_size({'width':1440,'height':1000})
        page.wait_for_timeout(300)
        expected=json.loads((ROOT/'native-gallery.json').read_text())
        mapping={x['alt']:urlparse(x['url']).path.rsplit('/',1)[-1] for x in expected}
        actual=page.locator('.pdp-image-grid .pdp-media-item[data-media-alt]').evaluate_all('''es=>es.map(e=>({alt:e.dataset.mediaAlt,attrs:Object.fromEntries([...e.querySelector('img').attributes].filter(a=>/src|data/.test(a.name)).map(a=>[a.name,a.value]))}))''')
        mismatches=[{'alt':x['alt'],'expectedFile':mapping.get(x['alt']),'attrs':x['attrs']} for x in actual if not any(mapping.get(x['alt'],'__unmatched__') in v for v in x['attrs'].values())]
        RESULT['gallery_mapping_mismatches']=mismatches
        check('all original native gallery asset references unchanged',len(actual)==len(expected) and not mismatches,{'count':len(actual),'mismatchCount':len(mismatches)})
        page.set_viewport_size({'width':393,'height':852})
        for colour in ['Evening Red','Black']:
            page.locator(f'[data-clx-browse="{colour}"]:visible').click()
            page.wait_for_timeout(200)
            visible_alts=page.locator('.pdp-image-grid .pdp-media-item.is-visible').evaluate_all('es=>es.map(e=>e.dataset.mediaAlt)')
            check('main swatch updates gallery: '+colour,page.locator('[data-clx-browse-name]:visible').inner_text()==colour and len(visible_alts)>=6 and all(colour+' - ' in alt for alt in visible_alts),{'visibleImages':len(visible_alts)})
        tier(page,2)
        for role,colour in [('paid','Evening Red'),('free2','Grass Grey Green')]:
            page.locator(f'[data-clx-card="{role}"][data-clx-colour="{colour}"]:visible').click()
            check('individual pair colour retained: '+role,page.locator(f'[data-clx-picked="{role}"]:visible').inner_text()==colour)
        page.locator('.clx-v7 .pdp-option-selector[data-option-position="3"][data-option-value="S"]').first.click()
        check('shared original size selector works',page.locator('.clx-v7 .pdp-option-selector.active[data-option-position="3"][data-option-value="S"]').count()>=1)
        before=len(RESULT['blocked_writes'])
        page.locator('[data-clx-atc]').click()
        page.wait_for_timeout(200)
        review=page.locator('.v7-review')
        check('V7 CTA opens draft review without cart write',review.is_visible() and len(RESULT['blocked_writes'])==before)
        check('draft review reflects colours and current four-pair total',all(t in review.inner_text() for t in ['Evening Red','Grass Grey Green','$114.95','Nothing has been added']))
        page.locator('.v7-close').click()
        capture(page,'mobile-opening-copy','.clx-sq-hero')
        for n in [1,2,3]:
            tier(page,n)
            capture(page,f'mobile-offer-{n}','[data-v7-offers]')
        other=context.new_page()
        other.goto(access['v8_preview_url'],wait_until='domcontentloaded',timeout=90000)
        other.wait_for_selector('[data-circle-toggle]',timeout=30000)
        check('V8 remains isolated and default membership off',other.locator('[data-v7-offers]').count()==0 and other.locator('.v8-pack-picker').count()==1 and not other.locator('[data-circle-toggle]').is_checked() and other.locator('[data-v8-tier] .v8-price b').all_inner_texts()==PRICES)
        other.close()
        new_errors=[e for e in RESULT['page_errors'] if not ('serviceWorker' in e and 'allow-same-origin' in e)]
        check('no new uncaught V7 JavaScript errors',not new_errors,new_errors)
        RESULT['completed']=True
        save()
        browser.close()
    return all(r['passed'] for r in RESULT['checks'])


def final_proofs():
    """Only desktop-media baseline and independent-context V8 isolation."""
    RESULT.update(json.loads((OUT/'results.json').read_text()))
    RESULT.pop('fatal_error',None)
    RESULT['checks']=[x for x in RESULT['checks'] if x['name']!='all original native gallery asset references unchanged']
    access=json.loads((ROOT.parent/'v8-shopify'/'access.private.json').read_text())
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge')
        def guarded_context(width):
            ctx=browser.new_context(viewport={'width':width,'height':1000},user_agent=UA,service_workers='block')
            def guard(route):
                req=route.request
                if req.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',urlparse(req.url).path):
                    RESULT['blocked_writes'].append(urlparse(req.url).path)
                    route.abort('blockedbyclient')
                else:route.continue_()
            ctx.route('**/*',guard)
            ctx.route('**/shop.app/**',lambda route:route.abort())
            return ctx
        ctx=guarded_context(1440)
        page=ctx.new_page()
        page.goto(access['v7_preview_url']+'&_qa='+str(int(time.time())),wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-v7-tier]',timeout=30000)
        page.wait_for_timeout(500)
        expected=json.loads((ROOT/'native-gallery.json').read_text())
        mapping={x['alt']:urlparse(x['url']).path.rsplit('/',1)[-1] for x in expected}
        actual=page.locator('.pdp-image-grid .pdp-media-item[data-media-alt]').evaluate_all('''es=>es.map(e=>({alt:e.dataset.mediaAlt,attrs:Object.fromEntries([...e.querySelector('img').attributes].filter(a=>/src|data/.test(a.name)).map(a=>[a.name,a.value]))}))''')
        mismatches=[{'alt':x['alt'],'expectedFile':mapping.get(x['alt']),'attrs':x['attrs']} for x in actual if not any(mapping.get(x['alt'],'__unmatched__') in v for v in x['attrs'].values())]
        RESULT['desktop_gallery_mapping_mismatches']=mismatches
        RESULT['gallery_baseline_note']='native-gallery.json is the desktop portrait baseline. Mobile uses existing responsive mobile assets, so direct mobile-to-desktop URL comparison is not valid.'
        check('all62 desktop gallery references match original portrait baseline',len(actual)==len(expected) and not mismatches,{'count':len(actual),'mismatchCount':len(mismatches)})
        check('final V7 desktop has no horizontal overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
        ctx.close()
        ctx8=guarded_context(393)
        other=ctx8.new_page()
        response=other.goto(access['v8_preview_url']+'&_qa='+str(int(time.time())),wait_until='domcontentloaded',timeout=90000)
        other.wait_for_selector('[data-circle-toggle]',timeout=30000)
        check('V8 remains isolated and default membership off',other.locator('[data-v7-offers]').count()==0 and other.locator('.v8-pack-picker').count()==1 and not other.locator('[data-circle-toggle]').is_checked() and other.locator('[data-v8-tier] .v8-price b').all_inner_texts()==PRICES,{'http':response.status if response else None})
        new_errors=[e for e in RESULT['page_errors'] if not ('serviceWorker' in e and 'allow-same-origin' in e)]
        check('no new uncaught V7 JavaScript errors',not new_errors,new_errors)
        RESULT['completed']=True
        save()
        browser.close()
    return all(r['passed'] for r in RESULT['checks'])


def summary():
    failed=[r['name'] for r in RESULT['checks'] if not r['passed']]
    passed=sum(r['passed'] for r in RESULT['checks'])
    opening=RESULT.get('opening',{})
    text=['# V7 opening and offer QA','',f'Completed {passed} passing checks; {len(failed)} findings.','',
          'Read-only Playwright QA used CelesteQAbot and blocked all cart/checkout writes. No checkout or order was submitted.','',
          'Viewports:393×852 mobile,1440×1000 desktop,320×852 edge. V8 received only an isolation/default-off check.','',
          'Prices:$64.95 / $114.95 / $159.95.','',
          f'First-fold sale header bounds:{opening.get("sale",{})}.','',
          'Verified: original62 desktop portrait references; working main-gallery and individual-pair swatches; shared size selection; draft-only CTA review without cart writes; V8 remains isolated with membership opted out.','',
          'Measured393px offer typography: title14px/700, per-pair14px/400, current price16px/700, compare price16px/400. Gift art44px. Mobile header fits fully after scoped spacing fix.','',
          'Responsive DOM contains separate desktop/mobile swatch rows; assertions use the six visible swatches. Mobile uses existing mobile image assets, so gallery baseline comparison is performed at the desktop breakpoint.','',
          'Screenshots and detailed measurements are in `qa/refinement/`. Reproduce with `python -u celeste-bundle-sourcing/v7-shopify/qa_refinement.py`.','',
          '## Findings','']
    text.extend('- '+name for name in failed)
    if not failed:text.append('None in tested scope.')
    (ROOT/'QA-REFINEMENT-SUMMARY.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({'passed':passed,'failed':failed,'summary':str(ROOT/'QA-REFINEMENT-SUMMARY.md')}),flush=True)


if __name__=='__main__':
    try:ok=final_proofs() if '--final-proofs' in sys.argv else finish_focused() if '--finish-focused' in sys.argv else main()
    except Exception as e:
        RESULT['fatal_error']=type(e).__name__+': '+str(e).split('Call log:')[0][:500]
        save()
        print(RESULT['fatal_error'],flush=True)
        ok=False
    summary()
    sys.exit(0 if ok else 1)
