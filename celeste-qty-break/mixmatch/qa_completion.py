"""Verify the incomplete-cart return journey against real Shopify cart state."""
import asyncio,json,re
import celeste_qa_ua  # noqa: F401
from playwright.async_api import async_playwright
from qa import URL,ROOT
from qa_live_rules import BASE,L,T,S,item
async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
        context=await browser.new_context(viewport={'width':390,'height':844})
        page=await context.new_page()
        try:
            await page.goto(URL,wait_until='domcontentloaded',timeout=90000)
            await page.locator('[data-mm-ready="true"]').wait_for(timeout=45000)
            r=await context.request.post(BASE+'/cart/add.js',data={'items':[item(T),item(S)]});assert r.ok
            await page.goto(BASE+'/cart?view=halara',wait_until='domcontentloaded')
            link=page.get_by_role('link',name='Complete your offer — choose 1 more item',exact=True)
            await link.click()
            await page.locator('[data-pk-count]').filter(has_text='2 / 3').wait_for(timeout=45000)
            await page.locator('[data-pk-slot="2"]').click()
            await page.locator('[data-mm-filter="Leggings"]').click()
            await page.locator('[data-mm-product]').click()
            await page.locator('[data-mm-axis="2"][data-mm-value="M"]').click()
            await page.locator('[data-pk-confirm]').click()
            await page.locator('[data-pk-atc]').evaluate('(el)=>el.scrollIntoView({block:"center"})')
            await page.locator('[data-pk-atc]').click()
            await page.wait_for_url(re.compile(r'/cart(?:\?|$)'),wait_until='domcontentloaded')
            cart=await (await context.request.get(BASE+'/cart.js')).json()
            lines=[i for i in cart['items'] if i.get('properties',{}).get('_clx_mixmatch')=='qa-a']
            assert sum(i['quantity'] for i in lines)==3,lines
            assert sum(i['final_line_price'] for i in lines)==7990,lines
            assert sorted(i['product_id'] for i in lines)==sorted([8009188376627,7846886309939,7846886277171])
            await page.screenshot(path=str(ROOT/'qa/completion-cart.png'),full_page=True)
            result={'existingItems':2,'addedItems':1,'sameGroup':True,'actualBundleCents':7990,'passed':True}
            (ROOT/'qa/live-completion.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
        finally:
            await context.request.post(BASE+'/cart/clear.js',data={});await browser.close()
if __name__=='__main__':asyncio.run(main())
