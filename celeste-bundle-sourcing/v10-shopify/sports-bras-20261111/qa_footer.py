"""Local cart frame QA. Fake carts only; all Celeste storefront traffic blocked."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlparse
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
from qa_local import ROOT, ORIGIN, UA, catalog, html, seed, BRA_ID


def long_cart(bra):
    rows=seed()
    rows.extend([dict(rows[0],key='qa-leg-5',id=900005,variant_id=900005),dict(rows[1],key='qa-leg-6',id=900006,variant_id=900006)])
    for i,(row,price) in enumerate(zip(rows,[5332,0,5332,0,5331,0])):
        row['properties']=dict(row['properties'],_sb_pair=str(i+1),_clx_v10_tier='3')
        row['final_price']=row['final_line_price']=price
    pack=next(p for p in bra['packs'] if p['colors']==['Black','Blue','Green'])
    variant=next(v for v in pack['variants'] if v['size']=='M')
    rows.append({'key':'qa-bra','id':variant['id'],'variant_id':variant['id'],'product_id':BRA_ID,
      'product_title':bra['title'],'quantity':1,'original_price':3995,'final_price':3995,'final_line_price':3995,
      'image':pack['image'],'options_with_values':[],'properties':{'_sb_addon':'1','_clx_bra_pack':pack['id']}})
    return {'items':rows,'item_count':7,'total_price':19990}


def fixture(bra,mode):
    markup=html(bra).replace('<body>','<body style="min-height:2600px"><div style="height:76px;background:#ddd">Existing page header</div>')
    if mode=='page':
        markup=markup.replace('class="sb-cart" data-sb-cart','class="sb-cart sb-cart--page" data-sb-cart-page data-sb-cart')
        markup=markup.replace('<button class="sb-cart__veil" data-sb-veil tabindex="-1" aria-label="Close your bag"></button>','')
        markup=markup.replace('<button class="sb-cart__x" data-sb-close aria-label="Close your bag">×</button>','<a class="sb-cart__back" href="/products/fixture">Keep shopping</a>')
    return markup


def bounds(page):
    return page.evaluate('''() => {
      const panel=document.querySelector('[data-sb-panel]'),body=document.querySelector('[data-sb-lines]'),foot=document.querySelector('[data-sb-foot]'),head=document.querySelector('.sb-cart__head'),oldStrip=document.querySelector('.sb-cart__won'),strip=oldStrip||document.querySelector('.sb-cart__shipping-unlocked');
      const box=el=>{const r=el.getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,height:r.height}};
      const elements=['.sb-cart__row--free','.sb-cart__row--save','.sb-cart__tot','[data-sb-go]','.sb-cart__fine'].filter(s=>document.querySelector(s)).map(s=>({selector:s,...box(document.querySelector(s))}));
      return {viewport:{width:innerWidth,height:innerHeight},pageScroll:scrollY,panel:box(panel),body:box(body),footer:box(foot),header:box(head),savingsStrip:strip?box(strip):null,elements,
        headerVisible:box(head).top>=-1&&box(head).bottom<=innerHeight+1&&(!oldStrip||(box(oldStrip).top>=-1&&box(oldStrip).bottom<=innerHeight+1)),
        scrollTop:body.scrollTop,scrollHeight:body.scrollHeight,clientHeight:body.clientHeight,
        visible:elements.every(r=>r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1),
        scrollContained:getComputedStyle(body).overflowY==='auto'&&body.scrollHeight>body.clientHeight,
        footerSeparated:body.getBoundingClientRect().bottom<=foot.getBoundingClientRect().top+1,
        total:document.querySelector('[data-sb-total]').textContent,checkout:document.querySelector('[data-sb-go]').textContent,
        typography:{total:getComputedStyle(document.querySelector('[data-sb-total]')).fontSize,button:getComputedStyle(document.querySelector('[data-sb-go]')).fontSize}};
    }''')


def run(browser,bra,mode,width,height,output,assets):
    context=browser.new_context(viewport={'width':width,'height':height},user_agent=UA,is_mobile=width<768,has_touch=width<768,service_workers='block',reduced_motion='reduce')
    page=context.new_page();page.set_default_timeout(12000)
    blocked=[];errors=[];data=long_cart(bra)
    def route(route):
        parsed=urlparse(route.request.url)
        if parsed.hostname in ('cdn.shopify.com','m.media-amazon.com'):route.continue_();return
        if parsed.hostname not in ('127.0.0.1','localhost'):blocked.append(route.request.url);route.abort();return
        if parsed.path in ('/','/cart'):
            route.fulfill(content_type='text/html',body=fixture(bra,mode));return
        if parsed.path.startswith('/assets/'):
            file=assets/Path(parsed.path).name
            route.fulfill(content_type='text/css' if file.suffix=='.css' else 'text/javascript',body=file.read_text(encoding='utf-8'));return
        if parsed.path=='/cart.js':route.fulfill(json=data);return
        blocked.append(route.request.url);route.abort()
    context.route('**/*',route)
    page.on('pageerror',lambda error:errors.append(str(error)))
    tag=f'{mode}-{width}'
    result={'mode':mode,'width':width,'height':height,'simulated':True,'storeRequests':0}
    checkout_label='Checkout Securely' if assets == ROOT/'after/assets' else 'CHECKOUT · $199.90'
    try:
        page.goto(ORIGIN+('/cart?view=halara' if mode=='page' else '/'),wait_until='domcontentloaded')
        page.wait_for_function('!!window.SBCart')
        if mode=='drawer':page.evaluate('window.SBCart.open()')
        page.wait_for_function('document.querySelectorAll(".sb-line").length===9')
        page.wait_for_function('document.querySelector("[data-sb-cart]").classList.contains("is-in")')
        page.wait_for_function('document.querySelector("[data-sb-panel]").getBoundingClientRect().right<=innerWidth+1')
        page.wait_for_function('document.querySelector("[data-sb-total]").textContent==="$199.90"')
        page.wait_for_function('[...document.querySelectorAll(".sb-line img")].filter(i=>i.getBoundingClientRect().top<innerHeight).every(i=>i.complete&&i.naturalWidth>0)')
        result['initial']=bounds(page)
        page.screenshot(path=str(output/f'{tag}-initial.png'))
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        page.evaluate('window.scrollTo(0,1200)')
        page.wait_for_function('[...document.querySelectorAll(".sb-line img")].filter(i=>i.getBoundingClientRect().bottom>0&&i.getBoundingClientRect().top<innerHeight).every(i=>i.complete&&i.naturalWidth>0)')
        result['scrolled']=bounds(page)
        result['lastRowReachable']=page.locator('.sb-line').last.evaluate('(el)=>{const r=el.getBoundingClientRect(),body=document.querySelector("[data-sb-lines]").getBoundingClientRect();return r.bottom<=body.bottom+1&&r.bottom>body.top}')
        page.screenshot(path=str(output/f'{tag}-scrolled.png'))
        # Browser toolbar / viewport changes must not leave checkout below the fold.
        resized=max(400,height-120)
        page.set_viewport_size({'width':width,'height':resized})
        page.wait_for_function('height=>innerHeight===height',arg=resized)
        result['resized']=bounds(page)
        page.screenshot(path=str(output/f'{tag}-resized.png'))
        # The optional upsell must remain reachable in a long six-legging cart.
        data['items']=data['items'][:-1];data['item_count']=6;data['total_price']=15995
        page.evaluate('window.SBCart.refresh()')
        page.wait_for_selector('.sb-up--bras')
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        result['upsellReachable']=page.locator('[data-sb-add-bra]').evaluate('(el)=>{const r=el.getBoundingClientRect(),body=document.querySelector("[data-sb-lines]").getBoundingClientRect();return r.top>=body.top-1&&r.bottom<=body.bottom+1}')
        result['checks']={
          'allFooterContentVisible':all(result[state]['visible'] for state in ['initial','scrolled','resized']),
          'bodyScrollsIndependently':all(result[state]['scrollContained'] for state in ['initial','scrolled','resized']),
          'footerDoesNotMoveOnScroll':abs(result['initial']['footer']['top']-result['scrolled']['footer']['top'])<1,
          'headerAndSavingsStayVisible':all(result[state]['headerVisible'] for state in ['initial','scrolled','resized']),
          'headerAndSavingsDoNotMoveOnScroll':all(abs(result['initial'][part]['top']-result['scrolled'][part]['top'])<1 for part in ['header','savingsStrip']),
          'lastRowAndUpsellReachable':result['lastRowReachable'] and result['upsellReachable'],
          'itemsDoNotOverlapFooter':all(result[state]['footerSeparated'] for state in ['initial','scrolled','resized']),
          'unchangedAmounts':all(result[state]['total']=='$199.90' and result[state]['checkout']==checkout_label for state in ['initial','scrolled','resized']),
          'noRuntimeErrors':not errors,'noStoreTraffic':not blocked}
        result['passed']=all(result['checks'].values())
        result['pageErrors']=errors;result['blockedRequests']=blocked
        (output/f'{tag}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    finally:context.close()
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--baseline',action='store_true');args=parser.parse_args()
    output=ROOT/'sticky-footer'/('qa-before' if args.baseline else 'qa-after');output.mkdir(parents=True,exist_ok=True)
    assets=ROOT/('sticky-footer/before/after/assets' if args.baseline else 'after/assets')
    bra=catalog();results=[]
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel=os.environ.get('CELESTE_QA_BROWSER_CHANNEL','msedge'),headless=True)
        try:
            for mode in ['drawer','page']:
                for width,height in [(393,852),(430,932),(375,667),(320,568),(1440,1000)]:
                    print(f'SIMULATED footer {mode} {width}x{height}',flush=True)
                    results.append(run(browser,bra,mode,width,height,output,assets))
        finally:browser.close()
    summary={'simulated':True,'storeRequests':0,'passed':all(r['passed'] for r in results),'cases':[{'mode':r['mode'],'width':r['width'],'passed':r['passed'],'checks':r['checks']} for r in results]}
    (output/'results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2))
    if not summary['passed'] and not args.baseline:raise SystemExit(1)


if __name__=='__main__':main()
