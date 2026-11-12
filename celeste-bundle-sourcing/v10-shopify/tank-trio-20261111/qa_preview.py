"""Verify the unpublished cart preview without placing orders or adding draft tanks."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'

def main():
    result = {'mode': 'unpublished theme visual QA', 'orderPlaced': False, 'views': []}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        context = browser.new_context(viewport={'width': 393, 'height': 852}, user_agent=UA,
                                      has_touch=True, is_mobile=True, service_workers='block')
        page = context.new_page()
        page.set_default_timeout(20000)
        try:
            print('Loading draft', flush=True)
            page.goto(URL, wait_until='domcontentloaded', timeout=60000)
            page.wait_for_selector('[data-clx-atc]', timeout=30000)
            result['theme'] = page.evaluate('window.Shopify.theme')
            assert result['theme']['id'] == 147176914995, result['theme']
            for selector in ['#shopify-pc__banner__btn-decline:visible', '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
                page.add_locator_handler(page.locator(selector).first, lambda loc: loc.evaluate('(e)=>e.click()'))
            page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="2"])').click()
            page.locator('button[data-v10-preset]').last.click()
            for position, value in [('2', '7/8 Length'), ('3', 'S')]:
                page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible').first.click()
            with page.expect_response(lambda r: '/cart/add' in r.url, timeout=30000) as add:
                page.locator('[data-clx-atc]:visible').first.click()
            result['cartAddStatus'] = add.value.status
            assert add.value.status == 200, 'No retries for rejected cart requests.'
            page.wait_for_selector('[data-sb-cart].is-open .sb-up--trio')
            page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===4')
            page.wait_for_function('''()=>[...document.querySelectorAll('[data-sb-lines] img')].every(i=>i.complete&&i.naturalWidth>0)''')
            result['cart'] = context.request.get('https://celestelamour.com/cart.js', headers={'User-Agent': UA}).json()
            result['cart'].pop('token', None)
            for width, height in [(393, 852), (430, 932)]:
                page.set_viewport_size({'width': width, 'height': height})
                page.locator('[data-sb-lines]').evaluate('(e)=>e.scrollTop=e.scrollHeight')
                page.wait_for_timeout(300)
                evidence = page.evaluate('''() => {
                    const r=document.querySelector('[data-sb-cart]'), u=r.querySelector('.sb-up--trio');
                    const t=r.querySelector('[data-sb-total]'), b=r.querySelector('[data-sb-go]');
                    const rect=e=>{let x=e.getBoundingClientRect();return {x:x.x,y:x.y,w:x.width,h:x.height,right:x.right,bottom:x.bottom}};
                    return {total:t.textContent,totalSize:getComputedStyle(t).fontSize,button:b.textContent,
                      upsell:u.innerText, size:u.querySelector('select').value, colors:[...u.querySelectorAll('.sb-trio__color')].map(x=>x.textContent),
                      noHorizontalOverflow:r.scrollWidth<=r.clientWidth,card:rect(u),
                      details:rect(u.querySelector('.sb-trio__details')),price:rect(u.querySelector('.sb-trio__price')),
                      image:u.querySelector('img').src};
                }''')
                assert evidence['total'] == '$114.95'
                assert '$114.95' in evidence['button'] and 'CHECKOUT' in evidence['button']
                assert evidence['size'] == 'S'
                assert evidence['noHorizontalOverflow']
                assert evidence['details']['right'] <= evidence['price']['x'] + 1
                file = f'draft-cart-{width}.png'
                page.locator('[data-sb-cart]').screenshot(path=str(ROOT / file))
                page.locator('.sb-up--trio').screenshot(path=str(ROOT / f'draft-upsell-{width}.png'))
                evidence.update({'width':width,'height':height,'screenshot':file})
                result['views'].append(evidence)
            page.locator('[data-sb-trio-size]').select_option('L')
            assert page.locator('[data-sb-trio-size]').input_value() == 'L'
            result['missingMediumDisabled'] = page.locator('[data-sb-trio-size] option[value="M"]').evaluate('(e)=>e.disabled')
            assert result['missingMediumDisabled']
            requests=[]
            page.on('request',lambda r: requests.append(r.url) if r.method=='POST' and '/cart/' in r.url else None)
            page.locator('[data-sb-add-trio]').click()
            page.wait_for_timeout(300)
            result['draftGuard']={'message': page.locator('[data-sb-cart-err]').inner_text(),'postRequests':requests}
            assert not requests and 'preview' in result['draftGuard']['message']
            result['passed']=True
        finally:
            print('Clearing isolated QA cart',flush=True)
            try: result['clearStatus']=context.request.post('https://celestelamour.com/cart/clear.js',headers={'User-Agent':UA},timeout=15000).status
            except Exception as e: result['cleanupError']=str(e)
            (ROOT / 'qa-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
            browser.close()
    print(json.dumps({k:v for k,v in result.items() if k!='cart'},indent=2),flush=True)

if __name__=='__main__': main()
