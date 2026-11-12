"""SIMULATED browser QA. Local HTTP fixtures only; never contacts Celeste storefront.

Runs the unchanged staged/deployed sb-cart.js and sb-cart.css against a local
Shopify-cart simulator. This verifies rendering and UI wiring, NOT live pricing,
stock, checkout, fulfillment, or Shopify add-to-cart acceptance.
"""
import json
import re
import os
from pathlib import Path
from urllib.parse import urlparse
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'compact-update/qa-local'
ORIGIN='http://127.0.0.1:8779'
BRA_ID=8065744306227
LEG_ID=8057659490355
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'

def catalog():
    source=json.loads((ROOT/'catalog/shopify-pack-metadata.json').read_text(encoding='utf-8'))
    images=json.loads((ROOT/'catalog/individual-image-urls.json').read_text(encoding='utf-8'))
    images=images.get('images',images)
    packs=[]
    for pack in source['packs'].values():
        packs.append({'id':re.sub('[^a-z0-9]+','-',pack['supplier_pack_name'].lower()).strip('-'),
            'label':pack['customer_pack_label'],'colors':pack['colours'],'image':pack['hero_image_url'],
            'images':[images.get(colour,'') for colour in pack['colours']],
            'variants':[{'id':int(pack['variants'][size]['shopify_variant_id'].rsplit('/',1)[-1]),'size':label,'available':True}
                for size,label in [('Small','S'),('Medium','M'),('Large','L'),('X-Large','XL')]]})
    return {'enabled':True,'productId':BRA_ID,'title':'UltraSculpt™ Sports Bras','price':3995,'compare':6999,'packs':packs}

def seed():
    image='https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678'
    return [{'key':f'qa-leg-{i+1}','id':900001+i,'variant_id':900001+i,'product_id':LEG_ID,
      'product_title':'UltraSculpt Leggings','title':'UltraSculpt Leggings','quantity':1,
      'original_price':6495,'final_price':price,'final_line_price':price,'image':image,
      'options_with_values':[{'name':'Color','value':'Black'},{'name':'Size','value':'S'},{'name':'Length','value':'7/8 length'}],
      'properties':{'_sb_set':'qa-leg-bundle','_sb_pair':str(i+1),'_sb_cmp':'6495','_sb_name':'UltraSculpt Leggings',
                    '_clx_v10_bundle':'qa-leg-bundle','_clx_v10_tier':'2'}}
      for i,price in enumerate([5748,0,5747,0])]

def html(bra):
    config={'moneyFormat':'${{amount}}','pricingMode':'cart','freeShippingThreshold':7500,
      'checkoutUrl':'/SIMULATION-NO-CHECKOUT','upsell':{'enabled':True,'trio':{'enabled':False},'braPack':bra},
      'strings':{'title':'Your bag','checkout':'CHECKOUT','remove_set':'Remove bundle','saved_prefix':'Nice! You saved','saved_suffix':'and shipping is free.','shipping_free':'FREE'}}
    return '''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><meta charset="utf-8">
    <title>SIMULATED sports bra cart preview</title><link rel="stylesheet" href="/assets/sb-cart.css">
    <style>body{margin:0;background:#eee;font-family:Arial,sans-serif}.qa-label{position:fixed;top:12px;left:12px;font-size:14px;color:#555;max-width:50%}
    /* Deliberately hostile theme defaults loaded after cart CSS: scoped compact
       controls must withstand the live theme's generic select sizing. */
    select,input{min-height:56px!important;height:56px!important;max-width:none;padding:16px 35px!important;line-height:24px!important;box-sizing:content-box;font-size:16px!important}
    </style></head><body>
    <p class="qa-label">SIMULATED LOCAL PREVIEW · No Shopify order or payment</p>
    <div class="sb-cart" data-sb-cart aria-hidden="true">
      <script type="application/json" data-sb-cart-config>'''+json.dumps(config,ensure_ascii=False)+'''</script>
      <button class="sb-cart__veil" data-sb-veil tabindex="-1" aria-label="Close your bag"></button>
      <div class="sb-cart__panel" data-sb-panel role="dialog" aria-modal="true" aria-label="Your bag">
        <div class="sb-cart__head"><h2 class="sb-cart__title" data-sb-cart-title>Your bag</h2><button class="sb-cart__x" data-sb-close aria-label="Close your bag">×</button></div>
        <p class="sb-cart__won" data-sb-won hidden><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8.6 6 12.5 14 3.9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span data-sb-won-text></span></p>
        <div class="sb-cart__scroll" data-sb-lines></div>
        <div class="sb-cart__foot" data-sb-foot hidden>
          <div class="sb-cart__tot"><span>Total</span><div class="sb-cart__prices"><s class="sb-cart__compare" data-sb-compare aria-label="Bundle value" hidden></s><b data-sb-total>—</b></div></div>
          <div class="sb-cart__row sb-cart__row--free" data-sb-ship-row><span>Shipping</span><b data-sb-ship>FREE</b></div>
          <button type="button" class="sb-cart__go" data-sb-go>Checkout Securely</button>
          <p class="sb-cart__err" data-sb-cart-err role="alert"></p><p class="sb-cart__fine">Free returns for 30 days.</p>
        </div>
      </div>
    </div><script>window.Shopify={routes:{root:'/'}};</script><script src="/assets/sb-cart.js"></script>
    </body></html>'''

def run_view(browser,width,height,bra):
    context=browser.new_context(viewport={'width':width,'height':height},user_agent=UA,
        is_mobile=width<700,has_touch=width<700,service_workers='block')
    page=context.new_page()
    page.set_default_timeout(20000)
    items=seed()
    calls=[]
    rejected=[]
    errors=[]
    def snapshot():
        return {'items':items,'item_count':sum(item['quantity'] for item in items),'total_price':sum(item['quantity']*item['final_price'] for item in items)}
    def route_handler(route):
        nonlocal items
        request=route.request
        parsed=urlparse(request.url)
        if parsed.hostname in ('cdn.shopify.com','m.media-amazon.com'):
            route.continue_()
            return
        if parsed.hostname not in ('127.0.0.1','localhost'):
            rejected.append(request.url)
            route.abort()
            return
        path=parsed.path
        if path=='/': route.fulfill(status=200,content_type='text/html',body=html(bra));return
        if path.startswith('/assets/'):
            asset=ROOT/'after'/path.lstrip('/')
            route.fulfill(status=200,content_type='text/css' if path.endswith('.css') else 'text/javascript',body=asset.read_text(encoding='utf-8'));return
        calls.append({'method':request.method,'path':path})
        if path=='/cart.js': route.fulfill(status=200,json=snapshot());return
        body=request.post_data_json or {}
        if path=='/cart/add.js':
            assert len(body['items'])==1 and body['items'][0]['quantity']==1
            incoming=body['items'][0]
            pack=next(pack for pack in bra['packs'] if any(v['id']==incoming['id'] for v in pack['variants']))
            items.append({'key':'qa-bra-'+incoming['properties']['_clx_bra_attempt'],'id':incoming['id'],'variant_id':incoming['id'],
                'product_id':BRA_ID,'product_title':bra['title'],'quantity':1,'original_price':3995,'final_price':3995,
                'final_line_price':3995,'image':pack['image'],'options_with_values':[], 'properties':incoming['properties']})
            route.fulfill(status=200,json={'items':[items[-1]]});return
        if path=='/cart/change.js':
            assert body['quantity']==0
            items=[item for item in items if item['key']!=body['id']]
            route.fulfill(status=200,json=snapshot());return
        if path=='/cart/update.js':
            items=[item for item in items if body['updates'].get(item['key'],1)!=0]
            route.fulfill(status=200,json=snapshot());return
        rejected.append(request.url)
        route.abort()
    context.route('**/*',route_handler)
    page.on('pageerror',lambda error:errors.append(str(error)))
    result={'mode':'SIMULATED local browser; not live Shopify proof','width':width,'height':height,'orderPlaced':False,'storeRequests':0}
    try:
        page.goto(ORIGIN+'/',wait_until='domcontentloaded')
        page.wait_for_function('!!window.SBCart')
        page.evaluate('window.SBCart.open()')
        page.wait_for_selector('.sb-up--bras')
        assert page.locator('[data-sb-total]').inner_text()=='$114.95'
        assert page.locator('[data-sb-go]').inner_text()=='Checkout Securely'
        initial_total_size=page.locator('[data-sb-total]').evaluate('(element)=>getComputedStyle(element).fontSize')
        assert page.locator('[data-sb-bra-pack] option').count()==3
        chosen=next(pack for pack in bra['packs'] if pack['colors']==['Black','Blue','Green'])
        page.locator('[data-sb-bra-pack]').select_option(chosen['id'])
        assert page.locator('[data-sb-bra-size]').input_value()==''
        assert page.locator('[data-sb-add-bra]').is_disabled()
        assert page.locator('[data-sb-add-bra]').inner_text()=='+ Add'
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        page.wait_for_function('[...document.querySelectorAll(".sb-up--bras img")].every(i=>i.complete&&i.naturalWidth>0)')
        result['layout']=page.locator('.sb-up--bras').evaluate('''element=>{
          let was=element.querySelector('.sb-bras__price s'),now=element.querySelector('.sb-bras__price strong');
          let selects=[...element.querySelectorAll('select')];
          return {noOverflow:element.scrollWidth<=element.clientWidth,oldPriceAbove:was.getBoundingClientRect().bottom<=now.getBoundingClientRect().top+1,
            fixedControlHeight:selects.every(s=>s.getBoundingClientRect().height===36),
            inlineControls:Math.abs(selects[0].getBoundingClientRect().top-selects[1].getBoundingClientRect().top)<1,
            compactHeight:element.getBoundingClientRect().height<=155};
        }''')
        assert all(result['layout'].values())
        result['cardHeight']=page.locator('.sb-up--bras').evaluate('(element)=>element.getBoundingClientRect().height')
        result['recommendedPacks']=page.locator('[data-sb-bra-pack] option').all_text_contents()
        page.locator('.sb-up--bras').screenshot(path=str(OUTPUT/f'upsell-{width}.png'))
        page.screenshot(path=str(OUTPUT/f'cart-before-{width}.png'))
        page.locator('[data-sb-bra-chart]').click()
        page.locator('[data-bra-band]').select_option('34')
        page.locator('[data-bra-cup]').select_option('D')
        assert 'Recommended: M' in page.locator('[data-bra-recommendation]').inner_text()
        assert page.locator('[data-sb-panel]').evaluate('(element)=>element.inert')
        page.screenshot(path=str(OUTPUT/f'chart-{width}.png'))
        page.locator('[data-bra-chart-choice="M"] button').click()
        assert page.locator('[data-sb-bra-size]').input_value()=='M'
        assert page.locator('[data-sb-bra-chart]').evaluate('(element)=>document.activeElement===element')
        page.locator('[data-sb-bra-chart]').click()
        page.keyboard.press('Escape')
        assert page.locator('.sb-bra-modal').count()==0
        assert page.locator('[data-sb-bra-chart]').evaluate('(element)=>document.activeElement===element')
        page.locator('[data-sb-add-bra]').click()
        page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===3')
        native=[item for item in items if item['product_id']==BRA_ID]
        assert len(native)==1 and native[0]['quantity']==1
        assert native[0]['final_line_price']==3995
        assert page.locator('.sb-line--bra .sb-line__now').all_text_contents()==['$39.95','$0.00','$0.00']
        assert page.locator('.sb-line--bra .sb-line__v').all_text_contents()==['Black · Size M','Blue · Size M','Green · Size M']
        assert page.locator('[data-sb-cart-title]').inner_text()=='Your bag (7)'
        assert page.locator('[data-sb-total]').inner_text()=='$154.90'
        assert page.locator('[data-sb-go]').inner_text()=='Checkout Securely'
        assert page.locator('[data-sb-total]').evaluate('(element)=>getComputedStyle(element).fontSize')==initial_total_size
        page.wait_for_function('[...document.querySelectorAll(".sb-line--bra img")].every(i=>i.complete&&i.naturalWidth>0)')
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        page.screenshot(path=str(OUTPUT/f'cart-after-{width}.png'))
        result['nativePackLines']=len(native)
        result['nativePackQuantity']=native[0]['quantity']
        result['nativePackVariant']=native[0]['variant_id']
        result['visibleRows']=3
        result['visiblePrices']=page.locator('.sb-line--bra .sb-line__now').all_text_contents()
        result['images']=page.locator('.sb-line--bra img').evaluate_all('(images)=>images.map(image=>image.src)')
        page.locator('.sb-line--bra .sb-line__rm').nth(1).click()
        page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===0')
        assert not any(item['product_id']==BRA_ID for item in items)
        assert page.locator('[data-sb-total]').inner_text()=='$114.95'
        assert page.locator('[data-sb-go]').inner_text()=='Checkout Securely'
        assert page.locator('[data-sb-cart-title]').inner_text()=='Your bag (4)'
        if width==393:
            for item,colour in zip(items,['Evening Red','Grass Grey Green','Black','Carbon']):
                item['options_with_values'][0]['value']=colour
            page.evaluate('window.SBCart.refresh()')
            page.wait_for_function('document.querySelector("[data-sb-bra-pack]").value==="red-grey-quetzal-green"')
            assert page.locator('[data-sb-bra-pack] option').count()==3
            assert page.locator('[data-sb-bra-size]').input_value()=='M'
            result['redGreenRecommendations']=page.locator('[data-sb-bra-pack] option').all_text_contents()
            page.wait_for_function('[...document.querySelectorAll(".sb-up--bras img")].every(i=>i.complete&&i.naturalWidth>0)')
            page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
            page.locator('.sb-up--bras').screenshot(path=str(OUTPUT/f'upsell-red-green-{width}.png'))
        assert not rejected, rejected
        assert not errors, errors
        result.update({'passed':True,'groupRemovePassed':True,'requests':calls,'pageErrors':errors,'blockedRequests':rejected})
    except Exception as error:
        result.update({'passed':False,'error':str(error),'pageErrors':errors,'blockedRequests':rejected})
        page.screenshot(path=str(OUTPUT/f'failure-{width}.png'))
        raise
    finally:
        (OUTPUT/f'qa-{width}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        context.close()
    return result

def main():
    print('Local QA: loading fixture catalog',flush=True)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    bra=catalog()
    (OUTPUT/'SIMULATED-config.json').write_text(json.dumps(bra,indent=2)+'\n',encoding='utf-8')
    (OUTPUT/'preview.html').write_text(html(bra),encoding='utf-8')
    results=[]
    print('Local QA: starting Playwright',flush=True)
    with sync_playwright() as playwright:
        print('Local QA: launching browser',flush=True)
        browser=playwright.chromium.launch(channel=os.environ.get('CELESTE_QA_BROWSER_CHANNEL','msedge'),headless=True,timeout=30000)
        try:
            for width,height in [(393,852),(430,932),(1440,1000)]:
                print(f'SIMULATED visual QA {width}×{height}',flush=True)
                results.append(run_view(browser,width,height,bra))
        finally: browser.close()
    summary={'mode':'SIMULATED ONLY; no live Shopify acceptance or checkout verified','passed':all(r['passed'] for r in results),'views':[{'width':r['width'],'passed':r['passed']} for r in results],'storeRequests':0,'orderPlaced':False}
    (OUTPUT/'qa-results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__': main()
