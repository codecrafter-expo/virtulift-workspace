"""SIMULATED native cart: local HTTP only; no Shopify writes, order or checkout."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from qa_footer import ORIGIN, UA, bounds, catalog as base_catalog, fixture, seed, sync_playwright
OUTPUT=Path(__file__).resolve().parent/'qa'
PID=8066080047155
VID=45331661324339


def catalog():
    value=base_catalog()
    images=json.loads((ROOT/'catalog/individual-image-square-grey-urls.json').read_text(encoding='utf-8'))
    assert len(images)==12
    for pack in value['packs']:
        pack['images']=[images[colour]['url'] for colour in pack['colors']]
    return value


def protected_fixture(mode):
    html=fixture(catalog(),mode)
    pattern=r'(<script type="application/json" data-sb-cart-config>)(.*?)(</script>)'
    match=re.search(pattern,html,re.S)
    config=json.loads(match.group(2))
    config['protection']={'enabled':True,'available':True,'productId':PID,'variantId':VID,'price':299}
    html=html[:match.start()]+match.group(1)+json.dumps(config)+match.group(3)+html[match.end():]
    html=html.replace('<div class="sb-cart__foot" data-sb-foot hidden>','<div class="sb-cart__foot" data-sb-foot hidden><div class="sb-protection" data-sb-protection hidden></div>')
    section=(ROOT/'after/sections/sb-cart.liquid').read_text(encoding='utf-8')
    guarantee=re.search(r'<p class="sb-cart__fine sb-cart__fine--guarantee">.*?</p>',section).group(0)
    return html.replace('<p class="sb-cart__fine">Free returns for 30 days.</p>',guarantee)


def measure(page):
    result=bounds(page)
    result.update(page.evaluate('''()=>{
      const row=document.querySelector('[data-sb-protection]'),main=row.querySelector('.sb-protection__main'),toggle=row.querySelector('[data-sb-protection-toggle]'),foot=document.querySelector('[data-sb-foot]');
      return {protected:toggle.getAttribute('aria-checked')==='true',fee:row.querySelector('.sb-protection__price').textContent,
        serviceRowHeight:row.getBoundingClientRect().height,mainHeight:main.getBoundingClientRect().height,
        rowBeforeTotal:row.getBoundingClientRect().bottom<=document.querySelector('.sb-cart__tot').getBoundingClientRect().top,
        toggleHeight:toggle.getBoundingClientRect().height,checkedLabel:row.querySelector('strong').textContent,
        guarantee:document.querySelector('.sb-cart__fine--guarantee').textContent.trim(),guaranteeIcon:!!document.querySelector('.sb-cart__fine--guarantee svg'),
        bodyHeight:document.querySelector('[data-sb-lines]').getBoundingClientRect().height,
        totalFont:getComputedStyle(document.querySelector('[data-sb-total]')).fontSize,
        totalWeight:getComputedStyle(document.querySelector('[data-sb-total]')).fontWeight,
        compareFont:getComputedStyle(document.querySelector('[data-sb-compare]')).fontSize,
        compareWeight:getComputedStyle(document.querySelector('[data-sb-compare]')).fontWeight,
        legTitles:[...document.querySelectorAll('.sb-line:not(.sb-line--bra) .sb-line__t')].map(e=>e.textContent),
        braTitles:[...document.querySelectorAll('.sb-line--bra .sb-line__t')].map(e=>e.textContent),
        thumbnails:(()=>{let leg=document.querySelector('.sb-line:not(.sb-line--bra) .sb-line__img').getBoundingClientRect();return [...document.querySelectorAll('.sb-line--bra .sb-line__img')].map(e=>({width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,legWidth:leg.width,legHeight:leg.height,fit:getComputedStyle(e).objectFit,ratio:getComputedStyle(e).aspectRatio}))})(),
        noOverflow:foot.scrollWidth<=foot.clientWidth&&row.scrollWidth<=row.clientWidth,
        savings:document.querySelector('[data-sb-saved]').textContent,compare:document.querySelector('[data-sb-compare]').textContent,
        physicalCount:document.querySelector('[data-sb-cart-title]').textContent,
        footerTotalCount:(foot.textContent.match(/\\$157\\.89/g)||[]).length};}'''))
    return result


def run(browser,width,height,mode):
    context=browser.new_context(viewport={'width':width,'height':height},user_agent=UA,is_mobile=width<768,has_touch=width<768,service_workers='block',reduced_motion='reduce')
    page=context.new_page();page.set_default_timeout(15000)
    bra=catalog()
    pack=next(p for p in bra['packs'] if p['colors']==['Black','Blue','Green'])
    variant=next(v for v in pack['variants'] if v['size']=='M')
    bra_item={'key':'qa-bra-polish','id':variant['id'],'variant_id':variant['id'],'product_id':bra['productId'],'product_title':bra['title'],'quantity':1,'original_price':3995,'final_price':3995,'final_line_price':3995,'image':pack['image'],'options_with_values':[],'properties':{'_sb_addon':'1','_sb_cmp':'6999','_clx_bra_attempt':'qa-polish','_clx_bra_pack':pack['id']}}
    items=seed()+[bra_item];attributes={};calls=[];blocked=[];errors=[]
    def snapshot():
        return {'items':items,'attributes':attributes,'item_count':sum(i['quantity'] for i in items),'total_price':sum(i['final_price']*i['quantity'] for i in items)}
    def route(r):
        nonlocal items,attributes
        parsed=urlparse(r.request.url)
        if parsed.hostname in ('cdn.shopify.com','m.media-amazon.com'):r.continue_();return
        if parsed.hostname not in ('127.0.0.1','localhost'):blocked.append(r.request.url);r.abort();return
        if parsed.path in ('/','/cart'):r.fulfill(content_type='text/html',body=protected_fixture(mode));return
        if parsed.path.startswith('/assets/'):
            file=ROOT/'after/assets'/Path(parsed.path).name
            r.fulfill(content_type='text/css' if file.suffix=='.css' else 'text/javascript',body=file.read_text(encoding='utf-8'));return
        calls.append(parsed.path)
        if parsed.path=='/cart.js':r.fulfill(json=snapshot());return
        data=r.request.post_data_json or {}
        if parsed.path=='/cart/add.js':
            assert len(data['items'])==1 and data['items'][0]['id']==VID and data['items'][0]['quantity']==1
            incoming=data['items'][0]
            items.append({'key':'qa-protection','id':VID,'variant_id':VID,'product_id':PID,'product_title':'Package protection','quantity':1,'original_price':299,'final_price':299,'final_line_price':299,'properties':incoming.get('properties',{})})
            r.fulfill(json={'items':[items[-1]]});return
        if parsed.path=='/cart/update.js':
            for item in items:
                item['quantity']=data.get('updates',{}).get(item['key'],item['quantity'])
                item['final_line_price']=item['final_price']*item['quantity']
            items=[i for i in items if i['quantity']>0]
            attributes.update(data.get('attributes',{}))
            r.fulfill(json=snapshot());return
        blocked.append(r.request.url);r.abort()
    context.route('**/*',route)
    page.on('pageerror',lambda e:errors.append(str(e)))
    tag=f'{mode}-{width}'
    result={'simulated':True,'storeRequests':0,'orderPlaced':False,'width':width,'height':height,'mode':mode}
    try:
        page.goto(ORIGIN+('/cart?view=halara' if mode=='page' else '/'),wait_until='domcontentloaded')
        page.wait_for_function('!!window.SBCart')
        if mode=='drawer':page.evaluate('window.SBCart.open()')
        page.wait_for_function('document.querySelector("[data-sb-total]").textContent==="$157.89"')
        page.wait_for_function('document.querySelector("[data-sb-panel]").getBoundingClientRect().right<=innerWidth+1')
        page.wait_for_function('[...document.querySelectorAll(".sb-line img")].every(i=>i.complete&&i.naturalWidth>0)')
        result['initial']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-on.png'))
        page.locator('[data-sb-foot]').screenshot(path=str(OUTPUT/f'{tag}-footer.png'))
        page.locator('[data-sb-lines]').evaluate('(el)=>el.scrollTop=el.scrollHeight')
        result['scrolled']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-scrolled.png'))
        page.locator('[data-sb-protection-info]').click()
        assert page.locator('[data-sb-protection-info]').get_attribute('aria-expanded')=='true'
        assert page.locator('[data-sb-protection-details] strong').all_text_contents()==["We've Got You Covered",'No-Hassle Replacements']
        assert page.locator('[data-sb-protection-details] p').all_text_contents()==['For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.','Get fast replacements on easily approved claims.']
        result['detailsFooterStable']=abs(measure(page)['footer']['top']-result['scrolled']['footer']['top'])<1
        page.screenshot(path=str(OUTPUT/f'{tag}-details.png'))
        page.locator('[data-sb-protection-info]').click()
        page.locator('[data-sb-protection-toggle]').click()
        page.wait_for_function('document.querySelector("[data-sb-total]").textContent==="$154.90"')
        result['off']=measure(page)
        assert attributes.get('clx_package_protection')=='off'
        assert not any(i['product_id']==PID for i in items)
        page.screenshot(path=str(OUTPUT/f'{tag}-off.png'))
        await_expression='window.SBCart.refresh()'
        page.evaluate(await_expression)
        assert page.locator('[data-sb-total]').inner_text()=='$154.90'
        assert page.locator('[data-sb-protection-toggle]').get_attribute('aria-checked')=='false'
        page.locator('[data-sb-protection-toggle]').click()
        page.wait_for_function('document.querySelector("[data-sb-total]").textContent==="$157.89"')
        assert len([i for i in items if i['product_id']==PID])==1
        page.set_viewport_size({'width':width,'height':480})
        page.wait_for_function('innerHeight===480')
        page.locator('[data-sb-lines]').evaluate('(el)=>el.scrollTop=el.scrollHeight')
        result['shorter']=measure(page)
        page.screenshot(path=str(OUTPUT/f'{tag}-shorter.png'))
        states=[result[s] for s in ('initial','scrolled','shorter')]
        result['checks']={
          'prices15pxNotExtraBold':all(s['totalFont']=='15px' and s['compareFont']=='15px' and s['totalWeight']=='600' and s['compareWeight']=='400' for s in states),
          'allV10TitlesTrademark':all(len(s['legTitles'])==4 and all(t=='UltraSculpt™ Leggings' for t in s['legTitles']) for s in states),
          'brasTitleUnchanged':all(len(s['braTitles'])==3 and all(t=='UltraSculpt™ Sports Bras' for t in s['braTitles']) for s in states),
          'braSquaresMatchLeggings':all(len(s['thumbnails'])==3 and all(t['width']==t['height']==t['legWidth']==t['legHeight'] and t['fit']=='cover' and t['ratio']=='1 / 1' for t in s['thumbnails']) for s in states),
          'nativeFeeOnce':snapshot()['total_price']==15789 and len([i for i in items if i['product_id']==PID])==1,
          'realToggleOffAndBackOn':result['off']['total']=='$154.90' and not result['off']['protected'] and result['shorter']['protected'],
          'defaultOnExactLabels':all(s['protected'] and s['checkedLabel']=='Package Protected' and s['fee']=='$2.99' for s in states),
          'savingsAndCountNotInflated':all(s['savings']=='−$174.89' and s['compare']=='$332.78' and s['physicalCount']=='Your bag (7)' for s in states),
          'compactAboveTotal':all(s['rowBeforeTotal'] and s['serviceRowHeight']<=62 and s['mainHeight']==44 and s['toggleHeight']==44 for s in states),
          'oneTotalAndActionOnlyCheckout':all(s['footerTotalCount']==1 and s['checkout']=='Checkout Securely' for s in states),
          'guaranteeAndOutlineDollarIcon':all(s['guarantee']=='30-day money-back guarantee' and s['guaranteeIcon'] for s in states),
          'headerFooterVisible':all(s['visible'] and s['headerVisible'] and s['footerSeparated'] for s in states),
          'footerPinnedWhileItemsScroll':abs(result['scrolled']['footer']['top']-result['initial']['footer']['top'])<1,
          'bodyRemainsUsableAt480':result['shorter']['bodyHeight']>=100,
          'detailsDoNotShiftFooter':result['detailsFooterStable'],
          'noOverflow':all(s['noOverflow'] for s in states),
          'noRuntimeErrorsOrStoreTraffic':not errors and not blocked}
        result['passed']=all(result['checks'].values())
        assert result['passed'],result['checks']
    except Exception as e:
        result['passed']=False;result['error']=str(e)
        page.screenshot(path=str(OUTPUT/f'{tag}-failure.png'))
        raise
    finally:
        result['errors']=errors;result['blockedRequests']=blocked;result['requests']=calls
        (OUTPUT/f'{tag}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        context.close()
    return result


if __name__=='__main__':
    OUTPUT.mkdir(parents=True,exist_ok=True)
    results=[]
    print('Launching local protection QA',flush=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        try:
            for width,height,mode in [(393,852,'page'),(430,932,'page'),(320,568,'page'),(1440,1000,'drawer')]:
                result=run(browser,width,height,mode);results.append(result)
                print(f'{mode} {width}: {result["passed"]}',flush=True)
        finally:browser.close()
    (OUTPUT/'results.json').write_text(json.dumps({'simulated':True,'passed':all(r['passed'] for r in results),'cases':results},indent=2)+'\n',encoding='utf-8')
