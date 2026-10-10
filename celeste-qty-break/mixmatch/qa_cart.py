"""Exercise cart transport using intercepted cart endpoints. No live cart writes."""
import asyncio,json,re
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.async_api import async_playwright
from qa import URL,ROOT
async def main():
    results=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
        for failure in [False,True]:
            context=await browser.new_context(viewport={'width':390,'height':844},extra_http_headers={'User-Agent':'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'})
            cart={'items':[]};calls=[]
            async def document(route):
                response=await route.fetch()
                html=await response.text()
                html=html.replace('"enabled": false','"enabled": true')
                await route.fulfill(response=response,body=html)
            async def transport(route):
                url=route.request.url;data=route.request.post_data_json if route.request.method=='POST' else None
                if '/cart/add.js' in url:
                    calls.append(data)
                    items=data['items'][:1] if failure else data['items']
                    cart['items'] += [{'key':'test-'+str(len(cart['items'])+i),'product_id':8007036370995,'variant_id':it['id'],'quantity':it['quantity'],'properties':it.get('properties',{})} for i,it in enumerate(items)]
                    await route.fulfill(status=422 if failure else 200,json={'description':'Simulated stock change'} if failure else {'items':cart['items']})
                elif '/cart/update.js' in url:
                    for item in cart['items']:item['quantity']=data.get('updates',{}).get(item['key'],item['quantity'])
                    cart['items']=[it for it in cart['items'] if it['quantity']]
                    await route.fulfill(json=cart)
                elif '/cart.js' in url:await route.fulfill(json=cart)
                else:await route.fulfill(content_type='text/html',body='<main>Intercepted test cart</main>')
            await context.route(re.compile(r'/products/ultrasculpt.*working-copy\?'),document)
            await context.route(re.compile(r'/cart(?:/[^?]*)?(?:\.js)?(?:\?.*)?$'),transport)
            page=await context.new_page()
            await page.goto(URL,wait_until='domcontentloaded',timeout=90000)
            await page.locator('[data-mm-ready="true"]').wait_for(timeout=45000)
            await page.locator('.pdp-option-selector[data-option-position="3"][data-option-value="M"]').first.click()
            await page.wait_for_timeout(200)
            await page.locator('[data-pk-atc]').evaluate('(el)=>el.scrollIntoView({block:"center"})')
            await page.locator('[data-pk-atc]').click()
            if failure:
                await page.get_by_text('Simulated stock change Your bundle was not added.',exact=True).wait_for(timeout=30000)
                assert cart['items']==[],cart
                results.append('Partial cart failure restores only the attempted bundle')
            else:
                await page.get_by_text('Intercepted test cart',exact=True).wait_for(timeout=30000)
                assert len(calls)==1 and len(calls[0]['items'])==3,calls
                assert len({it['properties']['_clx_mixmatch'] for it in calls[0]['items']})==1
                assert all(it['properties']['_clx_tier']=='3' and it['quantity']==1 for it in calls[0]['items'])
                results.append('One cart request sends all three real variant IDs with one bundle group')
                group=cart['items'][0]['properties']['_clx_mixmatch']
                cart['items']=cart['items'][:2]
                await page.add_script_tag(path=str(ROOT/'theme/assets/clx-pack-mixmatch-cart.js'))
                await page.get_by_role('link',name='Complete your offer — choose 1 more item').click()
                await page.locator('[data-pk-count]').filter(has_text='2 / 3').wait_for(timeout=45000)
                await page.locator('[data-pk-slot="2"]').click()
                await page.locator('[data-mm-filter="Tops"]').click()
                await page.locator('[data-mm-product]').click()
                await page.locator('[data-mm-axis="1"][data-mm-value="S"]').click()
                await page.locator('[data-pk-confirm]').click()
                await page.locator('[data-pk-atc]').evaluate('(el)=>el.scrollIntoView({block:"center"})')
                await page.locator('[data-pk-atc]').click()
                await page.get_by_text('Intercepted test cart',exact=True).wait_for(timeout=30000)
                assert len(calls)==2 and len(calls[-1]['items'])==1,calls
                assert calls[-1]['items'][0]['properties']['_clx_mixmatch']==group
                results.append('Cart completion restores existing items and adds only the missing item to the same group')
            await context.close()
        await browser.close()
    (ROOT/'qa/cart-transport.json').write_text(json.dumps({'checks':results,'liveCartWrites':False},indent=2))
    print(json.dumps(results))
if __name__=='__main__':asyncio.run(main())
