"""Authorized real-cart QA in isolated bot sessions; never places an order."""
import asyncio,json,re,sys
import celeste_qa_ua  # noqa: F401
from playwright.async_api import async_playwright
from qa import URL,ROOT
BASE='https://celestelamour.com'

async def main():
    report_path=ROOT/'qa/live-checkout.json'
    results=[r for r in json.loads(report_path.read_text()) if r['case']!=sys.argv[1]] if len(sys.argv)>1 and report_path.exists() else []
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
        for name,tier,outfit,total in [('mixed-three',3,True,7990),('leggings-five',5,False,14985),('single',1,False,4995)]:
            if len(sys.argv)>1 and name!=sys.argv[1]:continue
            context=await browser.new_context(viewport={'width':390,'height':844})
            page=await context.new_page();errors=[];events=[]
            page.on('pageerror',lambda e:errors.append({'message':str(e),'stack':e.stack}))
            page.on('request',lambda r:events.append({'url':r.url,'method':r.method,'type':r.resource_type}) if r.is_navigation_request() or '/cart' in r.url or 'view=mm-variant' in r.url else None)
            page.on('response',lambda r:events.append({'response':r.url,'status':r.status}) if '/cart' in r.url or 'view=mm-variant' in r.url else None)
            try:
                await page.goto(URL,wait_until='domcontentloaded',timeout=90000)
                await page.locator('[data-mm-ready="true"]').wait_for(timeout=45000)
                assert await page.locator('[data-mm-config]').evaluate('(el)=>JSON.parse(el.textContent).enabled')
                await page.locator('.pdp-option-selector[data-option-position="3"][data-option-value="M"]').first.click()
                await page.wait_for_timeout(250)
                if tier!=3:
                    await page.locator(f'[data-pk-tier][value="{tier}"]').check(force=True)
                    if tier==5:await page.locator('[data-mm-preset="leggings"]').click()
                if outfit:
                    await page.locator('[data-mm-preset="outfit"]').click()
                    for slot,category,size in [(1,'Tops','S'),(2,'Shorts','L')]:
                        await page.locator(f'[data-pk-slot="{slot}"]').click()
                        await page.locator(f'[data-mm-filter="{category}"]').click()
                        await page.locator('[data-mm-product]').click()
                        await page.locator(f'[data-mm-axis="1"][data-mm-value="{size}"]').click()
                        await page.locator('[data-pk-confirm]').click()
                assert await page.locator('[data-pk-total]').inner_text()==f'${total/100:.2f}'
                await page.locator('[data-pk-atc]').evaluate('(el)=>el.scrollIntoView({block:"center"})')
                await page.locator('[data-pk-atc]').click()
                await page.wait_for_url(re.compile(r'/cart(?:\?|$)'),timeout=45000,wait_until='domcontentloaded')
                response=await context.request.get(BASE+'/cart.js');assert response.ok
                cart=await response.json()
                merchandise=[i for i in cart['items'] if i['product_id'] in [8009188376627,7846886309939,7846886277171]]
                assert sum(i['quantity'] for i in merchandise)==tier,cart['item_count']
                actual=sum(i['final_line_price'] for i in merchandise)
                assert actual==total,(name,actual,total)
                assert all(bool(it.get('properties',{}).get('_clx_mixmatch'))==(tier>1) for it in merchandise)
                report={'case':name,'expectedCents':total,'actualMerchandiseCents':actual,'items':[{'variant':i['variant_id'],'quantity':i['quantity'],'options':i['variant_title'],'finalLinePrice':i['final_line_price'],'discounts':i['discounts']} for i in merchandise]}
                await page.screenshot(path=str(ROOT/'qa'/f'{name}-cart.png'),full_page=True)
                if tier>1:
                    await page.get_by_text('Checkout without package protection',exact=True).click()
                    await page.get_by_role('heading',name='Contact',exact=True).wait_for(timeout=45000)
                    text=await page.locator('body').inner_text()
                    (ROOT/'qa'/f'{name}-checkout.txt').write_text(text,encoding='utf-8')
                    await page.screenshot(path=str(ROOT/'qa'/f'{name}-checkout.png'),full_page=True)
                    assert f'${total/100:.2f}' in text,text[-5000:]
                    report['checkoutExpectedAmountVisible']=True
                    report['checkoutLoaded']=True
                report['errors']=errors
                results.append(report)
                (ROOT/'qa/live-checkout.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
                print(json.dumps(report),flush=True)
            except Exception:
                print(json.dumps({'case':name,'url':page.url,'body':(await page.locator('body').inner_text())[-12000:],'errors':errors,'events':events}),flush=True)
                await page.screenshot(path=str(ROOT/'qa'/f'{name}-failure.png'),full_page=True)
                raise
            finally:
                await context.request.post(BASE+'/cart/clear.js',data={})
                await context.close()
        await browser.close()
if __name__=='__main__':asyncio.run(main())
