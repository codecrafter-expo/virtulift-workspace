"""SIMULATED local footer review; no Celeste storefront requests or checkout."""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from qa_footer import ORIGIN, UA, bounds, catalog, fixture, seed, sync_playwright

OUTPUT=Path(__file__).resolve().parent/'qa'


def measure(page):
    result=bounds(page)
    result.update(page.evaluate('''() => {
      const total=document.querySelector('[data-sb-total]'),button=document.querySelector('[data-sb-go]'),footer=document.querySelector('[data-sb-foot]');
      return {totalWeight:getComputedStyle(total).fontWeight,totalFont:getComputedStyle(total).fontSize,
        buttonCase:getComputedStyle(button).textTransform,footerText:footer.innerText,
        checkoutLockWidth:getComputedStyle(button,'::before').width,
        checkoutLockHeight:getComputedStyle(button,'::before').height,
        checkoutLockSvg:getComputedStyle(button,'::before').backgroundImage.includes('data:image/svg+xml'),
        checkoutIconBefore:getComputedStyle(button,'::before').content==='""',
        checkoutGroupCentered:getComputedStyle(button).display==='flex'&&getComputedStyle(button).justifyContent==='center'&&getComputedStyle(button).alignItems==='center'&&getComputedStyle(button).gap==='8px',
        totalOccurrences:(footer.innerText.match(/\\$114\\.95/g)||[]).length,
        shipping:document.querySelector('[data-sb-ship]').textContent,
        shippingMessage:document.querySelector('.sb-cart__shipping-unlocked').textContent.trim(),
        shippingMessageInScroller:document.querySelector('.sb-cart__shipping-unlocked').parentElement===document.querySelector('[data-sb-lines]'),
        shippingBarTop:document.querySelector('.sb-cart__shipping-unlocked').getBoundingClientRect().top,
        shippingBarBottom:document.querySelector('.sb-cart__shipping-unlocked').getBoundingClientRect().bottom,
        savings:document.querySelector('[data-sb-saved]').textContent,
        savingsLabelColor:getComputedStyle(document.querySelector('.sb-cart__row--save span')).color,
        shippingLabelColor:getComputedStyle(document.querySelector('[data-sb-ship-row] span')).color,
        compare:document.querySelector('[data-sb-compare]').textContent,
        compareVisible:!document.querySelector('[data-sb-compare]').hidden,
        compareFont:getComputedStyle(document.querySelector('[data-sb-compare]')).fontSize,
        compareWeight:getComputedStyle(document.querySelector('[data-sb-compare]')).fontWeight,
        comparisonStruck:getComputedStyle(document.querySelector('[data-sb-compare]')).textDecorationLine.includes('line-through'),
        compareImmediatelyLeft:(()=>{const c=document.querySelector('[data-sb-compare]').getBoundingClientRect(),t=total.getBoundingClientRect();return c.right<=t.left&&t.left-c.right<=14&&Math.abs((c.top+c.bottom)/2-(t.top+t.bottom)/2)<=4})(),
        totalBeforeShipping:document.querySelector('.sb-cart__tot').getBoundingClientRect().bottom<=document.querySelector('[data-sb-ship-row]').getBoundingClientRect().top,
        noOldStickyStrip:!document.querySelector('[data-sb-won]'),
        totalSavingsShippingOrder:(()=>{const t=document.querySelector('.sb-cart__tot').getBoundingClientRect(),s=document.querySelector('.sb-cart__row--save').getBoundingClientRect(),h=document.querySelector('[data-sb-ship-row]').getBoundingClientRect();return t.bottom<=s.top&&s.bottom<=h.top})(),
        itemOverflowAuto:getComputedStyle(document.querySelector('[data-sb-lines]')).overflowY==='auto',
        scrollbarWidth:getComputedStyle(document.querySelector('[data-sb-lines]')).scrollbarWidth,
        webkitScrollbarDisplay:getComputedStyle(document.querySelector('[data-sb-lines]'),'::-webkit-scrollbar').display,
        webkitScrollbarWidth:getComputedStyle(document.querySelector('[data-sb-lines]'),'::-webkit-scrollbar').width,
        webkitScrollbarHeight:getComputedStyle(document.querySelector('[data-sb-lines]'),'::-webkit-scrollbar').height,
        noHorizontalOverflow:document.querySelector('[data-sb-panel]').scrollWidth<=document.querySelector('[data-sb-panel]').clientWidth};
    }'''))
    return result


def run(browser,width,height,mode):
    context=browser.new_context(viewport={'width':width,'height':height},user_agent=UA,is_mobile=width<768,has_touch=width<768,service_workers='block',reduced_motion='reduce')
    page=context.new_page();page.set_default_timeout(15000)
    rejected=[];errors=[]
    cart={'items':seed(),'item_count':4,'total_price':11495}
    def route(request):
        parsed=urlparse(request.request.url)
        if parsed.hostname in ('cdn.shopify.com','m.media-amazon.com'):request.continue_();return
        if parsed.hostname not in ('127.0.0.1','localhost'):rejected.append(request.request.url);request.abort();return
        if parsed.path in ('/','/cart'):request.fulfill(content_type='text/html',body=fixture(catalog(),mode));return
        if parsed.path.startswith('/assets/'):
            file=ROOT/'after/assets'/Path(parsed.path).name
            request.fulfill(content_type='text/css' if file.suffix=='.css' else 'text/javascript',body=file.read_text(encoding='utf-8'));return
        if parsed.path=='/cart.js':request.fulfill(json=cart);return
        rejected.append(request.request.url);request.abort()
    context.route('**/*',route)
    page.on('pageerror',lambda error:errors.append(str(error)))
    result={'simulated':True,'mode':mode,'width':width,'height':height,'storeRequests':0,'orderPlaced':False}
    tag=f'{mode}-{width}'
    try:
        page.goto(ORIGIN+('/cart?view=halara' if mode=='page' else '/'),wait_until='domcontentloaded')
        page.wait_for_function('!!window.SBCart')
        if mode=='drawer':page.evaluate('window.SBCart.open()')
        page.wait_for_function('document.querySelector("[data-sb-cart]").classList.contains("is-in")')
        page.wait_for_function('document.querySelector("[data-sb-panel]").getBoundingClientRect().right<=innerWidth+1')
        page.wait_for_function('document.querySelector("[data-sb-total]").textContent==="$114.95"')
        page.wait_for_function('[...document.querySelectorAll(".sb-line img")].every(i=>i.complete&&i.naturalWidth>0)')
        result['initial']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-initial.png'))
        page.locator('[data-sb-lines]').evaluate('(el)=>el.scrollTop=el.scrollHeight')
        page.evaluate('window.scrollTo(0,1000)')
        page.wait_for_function('[...document.querySelectorAll(".sb-up img")].every(i=>i.complete&&i.naturalWidth>0)')
        result['scrolled']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-scrolled.png'))
        page.locator('[data-sb-foot]').screenshot(path=str(OUTPUT/f'{tag}-footer.png'))
        shorter_height=min(520,max(480,height-200))
        page.set_viewport_size({'width':width,'height':shorter_height})
        page.wait_for_function('height=>innerHeight===height',arg=shorter_height)
        page.locator('[data-sb-lines]').evaluate('(el)=>el.scrollTop=el.scrollHeight')
        result['shorter']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-shorter.png'))
        # Exercise real input, not just scrollTop assignment: touch on mobile,
        # wheel on desktop. The shorter viewport guarantees scrollable content.
        page.locator('[data-sb-lines]').evaluate('(el)=>el.scrollTop=0')
        gesture_before=measure(page)
        scroll_box=page.locator('[data-sb-lines]').bounding_box()
        gesture_x=scroll_box['x']+scroll_box['width']/2
        gesture_y=scroll_box['y']+scroll_box['height']*.65
        if width<768:
            cdp=context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':gesture_x,'y':gesture_y}]})
            for step in range(1,9):
                cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':gesture_x,'y':gesture_y-step*15}]})
                page.wait_for_timeout(16)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            cdp.detach()
            gesture_type='touch'
        else:
            page.mouse.move(gesture_x,gesture_y)
            page.mouse.wheel(0,200)
            gesture_type='wheel'
        page.wait_for_function('document.querySelector("[data-sb-lines]").scrollTop>0')
        gesture_after=measure(page)
        result['gesture']={'type':gesture_type,'beforeScrollTop':gesture_before['scrollTop'],'afterScrollTop':gesture_after['scrollTop'],
          'headerStayedPinned':abs(gesture_before['header']['top']-gesture_after['header']['top'])<1,
          'footerStayedPinned':abs(gesture_before['footer']['top']-gesture_after['footer']['top'])<1}
        states=[result[s] for s in ('initial','scrolled','shorter')]
        result['checks']={
          'totalAppearsOnceInFooter':all(s['totalOccurrences']==1 for s in states),
          'total18px600':all(s['totalFont']=='18px' and s['totalWeight']=='600' for s in states),
          'checkoutExactTitleCase':all(s['checkout']=='Checkout Securely' and s['buttonCase']=='none' for s in states),
          'checkoutLock16by18SvgBeforeLabel':all(s['checkoutLockWidth']=='16px' and s['checkoutLockHeight']=='18px' and s['checkoutLockSvg'] and s['checkoutIconBefore'] for s in states),
          'checkoutIconAndLabelCentered':all(s['checkoutGroupCentered'] for s in states),
          'totalsAndSavingsUnchanged':all(s['total']=='$114.95' and s['savings']=='−$144.85' and s['shipping']=='FREE' for s in states),
          'comparison25980At18px':all(s['compare']=='$259.80' and s['compareVisible'] and s['compareFont']=='18px' and s['compareWeight']=='400' and s['comparisonStruck'] for s in states),
          'savingsAndShippingLabelsCartGreen':all(s['savingsLabelColor']=='rgb(7, 89, 75)' and s['shippingLabelColor']=='rgb(7, 89, 75)' for s in states),
          'comparisonImmediatelyLeftOfPayable':all(s['compareImmediatelyLeft'] for s in states),
          'totalSavingsThenShipping':all(s['totalSavingsShippingOrder'] for s in states),
          'exactShippingMessageInsideScroller':all(s['shippingMessage']=="You've unlocked FREE SHIPPING!" and s['shippingMessageInScroller'] and s['noOldStickyStrip'] for s in states),
          'shippingBarScrollsWithItems':abs((result['scrolled']['shippingBarTop']-result['initial']['shippingBarTop'])+(result['scrolled']['scrollTop']-result['initial']['scrollTop']))<1,
          'shippingBarLeavesViewInShorterCart':result['shorter']['shippingBarBottom']<=result['shorter']['body']['top']+1,
          'headerAndFooterAlwaysVisible':all(s['visible'] and s['headerVisible'] for s in states),
          'headerSavingsFooterStableOnScroll':all(abs(result['initial'][part]['top']-result['scrolled'][part]['top'])<1 for part in ('header','footer')),
          'itemsScrollIndependently':all(s['itemOverflowAuto'] and s['footerSeparated'] for s in states),
          'scrollbarsVisuallyHidden':all(s['scrollbarWidth']=='none' and s['webkitScrollbarDisplay']=='none' and s['webkitScrollbarWidth']=='0px' and s['webkitScrollbarHeight']=='0px' for s in states),
          'realGestureScrollWorks':result['gesture']['afterScrollTop']>result['gesture']['beforeScrollTop'] and result['gesture']['headerStayedPinned'] and result['gesture']['footerStayedPinned'],
          'noHorizontalOverflow':all(s['noHorizontalOverflow'] for s in states),
          'noRuntimeErrors':not errors,'noUnexpectedTraffic':not rejected}
        result['passed']=all(result['checks'].values())
        assert result['passed'],result['checks']
    except Exception as error:
        result['passed']=False;result['error']=str(error)
        page.screenshot(path=str(OUTPUT/f'{tag}-failure.png'))
        raise
    finally:
        result['pageErrors']=errors;result['blockedRequests']=rejected
        (OUTPUT/f'{tag}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        context.close()
    return result


if __name__=='__main__':
    OUTPUT.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        try:
            for width,height,mode in [(393,852,'page'),(430,932,'page'),(320,568,'page'),(1440,1000,'drawer')]:
                result=run(browser,width,height,mode);results.append(result)
                print(f'SIMULATED {mode} {width}: {result["passed"]}',flush=True)
        finally:browser.close()
    summary={'simulated':True,'storeRequests':0,'orderPlaced':False,'passed':all(r['passed'] for r in results),'cases':[{'width':r['width'],'mode':r['mode'],'checks':r['checks']} for r in results]}
    (OUTPUT/'results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
