"""Draft-only sports-bra cart QA. Isolated bot-labelled carts; no checkout/order."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
ORIGIN = 'https://celestelamour.com'
PRODUCT_ID = 8065744306227

def cart_request(page, path, method='GET'):
    """Use the storefront session and its bot-tagged browser UA.

    Only read-only cart GET and idempotent isolated-cart clear may retry a 429.
    Product additions remain single-attempt UI operations below.
    """
    assert (path, method) in [('cart.js','GET'), ('cart/clear.js','POST')]
    return page.evaluate('''async ({path,method}) => {
      const root=window.Shopify?.routes?.root || '/';
      for(let attempt=1;attempt<=3;attempt++) {
        const abort=new AbortController(), timer=setTimeout(()=>abort.abort(),15000);
        let response, body;
        try {
          response=await fetch(root+path, {method,credentials:'same-origin',
            headers:{Accept:'application/json'},signal:abort.signal});
          body=await response.text();
        } finally { clearTimeout(timer); }
        if(response.status===429 && attempt<3) {
          const retryAfter=response.headers.get('Retry-After');
          const numeric=retryAfter===null ? NaN : Number(retryAfter);
          const dateDelay=retryAfter && !Number.isFinite(numeric) ? (Date.parse(retryAfter)-Date.now())/1000 : NaN;
          const seconds=Number.isFinite(numeric) ? numeric : Number.isFinite(dateDelay) ? dateDelay : 5*attempt;
          await new Promise(resolve=>setTimeout(resolve,Math.max(1,Math.min(30,seconds))*1000));
          continue;
        }
        let data=null;
        try { data=JSON.parse(body); } catch (_) {}
        return {status:response.status,ok:response.ok,data,attempts:attempt};
      }
    }''',{'path':path,'method':method})

def cart(page):
    response=cart_request(page,'cart.js')
    assert response['ok'] and isinstance(response['data'],dict), f"Cart request failed ({response['status']})"
    return response['data']

def compact_cart(value):
    return {'total_price':value['total_price'], 'item_count':value['item_count'], 'items':[
        {key:line.get(key) for key in ['key','product_id','variant_id','quantity','original_price','final_price','final_line_price']}
        for line in value['items']]}

def footer(page):
    return page.evaluate('''() => {
      const total=document.querySelector('[data-sb-total]'), button=document.querySelector('[data-sb-go]');
      return {total:total.textContent,button:button.textContent,totalSize:getComputedStyle(total).fontSize,
        buttonDisabled:button.disabled};
    }''')

def add_leggings(page):
    page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="2"])').click()
    page.locator('button[data-v10-preset]').last.click()
    for position, value in [('2','7/8 Length'), ('3','S')]:
        page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible').first.click()
    with page.expect_response(lambda response:'/cart/add' in response.url and response.request.method=='POST',timeout=30000) as added:
        page.locator('[data-clx-atc]:visible').first.click()
    assert added.value.status == 200, f'Legging add failed ({added.value.status}); no retry'
    page.wait_for_selector('[data-sb-cart].is-open .sb-up--bras')

def ensure_images(page, selector):
    page.wait_for_function('''selector => [...document.querySelectorAll(selector+' img')].every(i=>i.complete&&i.naturalWidth>0)''',arg=selector)

def check_view(browser, url, theme_id, width, height, output):
    mobile = width < 700
    context = browser.new_context(viewport={'width':width,'height':height},user_agent=UA,
                                  has_touch=mobile,is_mobile=mobile,service_workers='block')
    page = context.new_page()
    page.set_default_timeout(25000)
    result = {'width':width,'height':height,'mobile':mobile,'orderPlaced':False}
    errors = []
    cart_responses = []
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('response',lambda response:cart_responses.append({'method':response.request.method,'status':response.status,'path':urlparse(response.url).path}) if '/cart' in urlparse(response.url).path else None)
    try:
        page.goto(url,wait_until='domcontentloaded',timeout=60000)
        page.wait_for_selector('[data-clx-atc]',timeout=30000)
        theme = page.evaluate('window.Shopify.theme')
        result['theme'] = theme
        assert int(theme['id']) == theme_id, f'Wrong theme: {theme}'
        assert theme.get('role') != 'main', 'Refusing tests on live theme'
        for selector in ['#shopify-pc__banner__btn-decline:visible','[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first,lambda loc:loc.evaluate('(element)=>element.click()'))
        cleared=cart_request(page,'cart/clear.js','POST')
        assert cleared['ok'], f"Could not clear isolated QA cart ({cleared['status']})"
        add_leggings(page)
        initial = cart(page)
        assert initial['total_price'] == 11495, compact_cart(initial)
        initial_rows = page.locator('[data-sb-lines] .sb-line').count()
        initial_title = page.locator('[data-sb-cart-title]').inner_text()
        initial_footer = footer(page)
        assert initial_footer['total'] == '$114.95' and '$114.95' in initial_footer['button']
        assert 'CHECKOUT' in initial_footer['button']
        config = page.locator('[data-sb-cart-config]').evaluate('(element)=>JSON.parse(element.textContent).upsell.braPack')
        assert config['enabled'] is True and config['productId'] == PRODUCT_ID
        assert len(config['packs']) == 13
        assert sum(len(pack['variants']) for pack in config['packs']) == 52
        assert page.locator('[data-sb-bra-size]').input_value() == '', 'Bra size must not copy legging size'
        assert page.locator('[data-sb-add-bra]').is_disabled()
        assert page.locator('[data-sb-add-bra]').inner_text() == '+ Add'
        assert page.locator('.sb-bras__event').inner_text() == 'Black Friday'
        assert '🔥' not in page.locator('.sb-up--bras').inner_text()
        # Choose only from the three currently rendered, colour-ranked suppliers.
        rendered_ids = page.locator('[data-sb-bra-pack] option').evaluate_all('(options)=>options.map(option=>option.value)')
        assert len(rendered_ids)==3 and len(set(rendered_ids))==3
        candidates = [pack for pack in config['packs'] if pack['id'] in rendered_ids and any(v['size']=='M' and v['available'] for v in pack['variants'])]
        assert candidates, 'No rendered supplier pack has size M available'
        chosen = next((pack for pack in candidates if set(pack['colors']) == {'Black','Blue','Green'}), candidates[0])
        result['renderedPackChoices'] = rendered_ids
        page.locator('[data-sb-bra-pack]').select_option(chosen['id'])
        expected_variant = next(variant for variant in chosen['variants'] if variant['size']=='M')
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        ensure_images(page,'.sb-up--bras')
        result['layout'] = page.locator('.sb-up--bras').evaluate('''element=>{
          const price=element.querySelector('.sb-bras__price'),was=price.querySelector('s'),now=price.querySelector('strong');
          return {cardWidth:element.clientWidth,cardScrollWidth:element.scrollWidth,
            oldPriceAbove:was.getBoundingClientRect().bottom<=now.getBoundingClientRect().top+1,
            cardHeight:element.getBoundingClientRect().height,
            controlHeights:[...element.querySelectorAll('select')].map(select=>select.getBoundingClientRect().height),
            title:element.querySelector('.sb-bras__name').textContent,
            hero:element.querySelector('img').src};
        }''')
        assert result['layout']['cardScrollWidth'] <= result['layout']['cardWidth'] + 1
        assert result['layout']['oldPriceAbove']
        assert all(height==36 for height in result['layout']['controlHeights'])
        page.locator('.sb-up--bras').screenshot(path=str(output/f'upsell-{width}.png'))
        page.locator('[data-sb-bra-chart]').click()
        page.wait_for_selector('.sb-bra-modal')
        assert page.locator('[data-sb-panel]').evaluate('(element)=>element.inert')
        page.locator('[data-bra-band]').select_option('34')
        page.locator('[data-bra-cup]').select_option('D')
        assert 'Recommended: M' in page.locator('[data-bra-recommendation]').inner_text()
        page.locator('.sb-bra-modal__panel').screenshot(path=str(output/f'size-chart-{width}.png'))
        page.locator('[data-bra-chart-choice="M"] button').click()
        assert page.locator('.sb-bra-modal').count() == 0
        assert page.locator('[data-sb-bra-size]').input_value() == 'M'
        assert not page.locator('[data-sb-panel]').evaluate('(element)=>element.inert')
        assert page.locator('[data-sb-bra-chart]').evaluate('(element)=>element===document.activeElement')
        # Verify Escape dismissal restores keyboard focus, not the underlying drawer.
        page.locator('[data-sb-bra-chart]').click()
        page.keyboard.press('Escape')
        assert page.locator('.sb-bra-modal').count() == 0
        assert page.locator('[data-sb-cart]').evaluate('(element)=>element.classList.contains("is-open")')
        assert page.locator('[data-sb-bra-chart]').evaluate('(element)=>element===document.activeElement')
        assert page.locator('[data-sb-add-bra]').is_enabled()
        with page.expect_response(lambda response:'/cart/add.js' in response.url and response.request.method=='POST') as add:
            page.locator('[data-sb-add-bra]').click()
        assert add.value.status == 200, f'Bra add failed ({add.value.status}); no retry'
        page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===3')
        after = cart(page)
        bra_lines = [line for line in after['items'] if line['product_id']==PRODUCT_ID]
        assert len(bra_lines)==1, 'Fulfillment must receive one native pack line'
        bra = bra_lines[0]
        assert bra['variant_id']==expected_variant['id'] and bra['quantity']==1
        assert bra['original_price']==3995 and bra['final_price']==3995 and bra['final_line_price']==3995
        assert after['total_price']==initial['total_price']+3995
        assert page.locator('[data-sb-lines] .sb-line').count()==initial_rows+3
        assert page.locator('.sb-line--bra .sb-line__now').all_text_contents()==['$39.95','$0.00','$0.00']
        assert page.locator('.sb-line--bra .sb-line__v').all_text_contents()==[f'{colour} · Size M' for colour in chosen['colors']]
        before_count=int(re.search(r'\((\d+)\)',initial_title).group(1))
        assert f'({before_count+3})' in page.locator('[data-sb-cart-title]').inner_text()
        after_footer=footer(page)
        assert after_footer['total']=='$154.90' and '$154.90' in after_footer['button']
        assert after_footer['totalSize']==initial_footer['totalSize'], 'Footer typography changed'
        assert not after_footer['buttonDisabled']
        ensure_images(page,'.sb-line--bra')
        page.locator('[data-sb-lines]').evaluate('(element)=>element.scrollTop=element.scrollHeight')
        page.screenshot(path=str(output/f'cart-with-bras-{width}.png'))
        result.update({'selectedPack':chosen['id'],'variant':expected_variant['id'],'nativeBraLines':len(bra_lines),
                       'virtualBraRows':3,'before':compact_cart(initial),'after':compact_cart(after),
                       'initialFooter':initial_footer,'afterFooter':after_footer})
        page.locator('.sb-line--bra .sb-line__rm').nth(1).click()
        page.wait_for_function('document.querySelectorAll(".sb-line--bra").length===0')
        remaining=cart(page)
        assert not any(line['product_id']==PRODUCT_ID for line in remaining['items'])
        assert remaining['total_price']==initial['total_price']
        assert footer(page)['total']==initial_footer['total']
        assert footer(page)['button']==initial_footer['button']
        result['groupRemovalPassed']=True
        result['pageErrors']=errors
        result['passed']=True
    except Exception as error:
        result['passed']=False
        result['error']=str(error)
        try: page.screenshot(path=str(output/f'failure-{width}.png'))
        except Exception: pass
        raise
    finally:
        try:
            cleanup=cart_request(page,'cart/clear.js','POST')
            result['cleanupStatus']=cleanup['status']
            result['cleanupAttempts']=cleanup['attempts']
            result['cleanupEmpty']=bool(cleanup['ok'] and cleanup['data'] and cleanup['data'].get('item_count')==0)
        except Exception as error: result['cleanupError']=str(error)
        result['cartResponses']=cart_responses
        (output/f'qa-{width}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        context.close()
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--url',required=True,help='V10 URL with the unpublished preview_theme_id')
    parser.add_argument('--output',default=str(ROOT/'qa'))
    parser.add_argument('--channel',default='msedge')
    parser.add_argument('--single-view',action='store_true',help='Only run 393px for a low-traffic retry')
    args=parser.parse_args()
    theme_id=int(parse_qs(urlparse(args.url).query)['preview_theme_id'][0])
    output=Path(args.output)
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel=args.channel,headless=True)
        try:
            for width,height in ([(393,852)] if args.single_view else [(393,852),(430,932),(1440,1000)]):
                print(f'Checking draft cart {width}×{height}',flush=True)
                results.append(check_view(browser,args.url,theme_id,width,height,output))
        finally: browser.close()
    summary={'passed':all(result['passed'] for result in results),'orderPlaced':False,'views':[{'width':r['width'],'passed':r['passed'],'cleanupEmpty':r.get('cleanupEmpty')} for r in results]}
    (output/'qa-results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__': main()
