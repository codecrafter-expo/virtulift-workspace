"""Bot-labelled browser QA against the unpublished theme only."""
import asyncio,json,re
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parent
URL='https://celestelamour.com/products/ultrasculpt%E2%84%A2-high-rise-pocket-legging-packs-working-copy?preview_theme_id=146288148531&view=tc-pack-mixmatch'
async def main():
    out=ROOT/'qa';out.mkdir(exist_ok=True)
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
        context=await browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1)
        # Exercise review-mode UI without writing carts; live checkout has its own test.
        async def review_document(route):
            response=await route.fetch()
            await route.fulfill(response=response,body=(await response.text()).replace('"enabled": true','"enabled": false'))
        await context.route(re.compile(r'/products/ultrasculpt.*working-copy\?'),review_document)
        page=await context.new_page();errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        await page.goto(URL,wait_until='domcontentloaded',timeout=90000)
        await page.locator('[data-mm-ready="true"]').wait_for(timeout=45000)
        checks=[]
        async def check(name,condition):
            assert condition,name
            checks.append(name)
        await check('All 569 variants loaded, including leggings beyond the Ajax limit',await page.locator('[data-mixmatch]').get_attribute('data-mm-variant-counts')=='270,125,174')
        await page.locator('.pdp-option-selector[data-option-position="3"][data-option-value="M"]').first.click()
        await page.wait_for_timeout(250)
        await check('Main size completes all default leggings',await page.locator('[data-pk-count]').inner_text()=='3 / 3')
        await page.locator('[data-mm-preset="outfit"]').click()
        await check('Tops and shorts require their own size',await page.locator('[data-pk-count]').inner_text()=='1 / 3')
        for slot,category,size in [(1,'Tops','S'),(2,'Shorts','L')]:
            await page.locator('[data-pk-slot="'+str(slot)+'"]').click()
            await page.locator('[data-mm-filter="'+category+'"]').click()
            await page.locator('[data-mm-product]').click()
            await page.locator('[data-mm-axis="1"][data-mm-value="'+size+'"]').click()
            if slot==1:
                await page.locator('[data-mm-back]').click()
                await page.locator('[data-mm-product]').click()
                await check('Back retains uncommitted size',await page.locator('[data-mm-value="S"]').get_attribute('aria-pressed')=='true')
                await page.screenshot(path=str(out/'mobile-options.png'))
            await page.locator('[data-pk-confirm]').click()
        await check('Mixed products and independent sizes complete',await page.locator('[data-pk-count]').inner_text()=='3 / 3')
        await check('Cheapest mixed item free',await page.locator('[data-pk-total]').inner_text()=='$79.90')
        await check('Mixed price label',await page.locator('.clx-pk__per-label').inner_text()==' average per item')
        await page.locator('.pdp-option-selector[data-option-position="3"][data-option-value="L"]').first.click()
        await page.wait_for_timeout(250)
        await check('Manual top size survives main size change','S' in await page.locator('[data-pk-slot="1"]').inner_text())
        before=await page.locator('[data-pk-slot="1"]').inner_text()
        await page.locator('[data-pk-slot="1"]').click()
        await page.locator('[data-mm-filter="Leggings"]').click()
        await page.locator('[data-mm-product]').click()
        await page.keyboard.press('Escape')
        await check('Escape closes picker after replacing its contents',await page.locator('[data-pk-overlay]').get_attribute('data-open')=='false')
        await check('Cancel preserves existing item',await page.locator('[data-pk-slot="1"]').inner_text()==before)
        await page.locator('[data-pk-atc]').evaluate('(el)=>el.scrollIntoView({block:"center"})')
        await page.locator('[data-pk-atc]').click()
        await check('Preview summary opens without live cart write',await page.locator('.mm-review').is_visible())
        await page.keyboard.press('Escape')
        await page.locator('[data-pk-tier][value="5"]').check(force=True)
        await page.locator('[data-mm-preset="leggings"]').click()
        await check('Five-piece offer has five slots',await page.locator('[data-pk-slot]').count()==5)
        await check('Five leggings pay for three',await page.locator('[data-pk-total]').inner_text()=='$149.85')
        for width in [375,390,430,1440]:
            await page.set_viewport_size({'width':width,'height':900 if width>500 else 844})
            await page.locator('[data-mixmatch]').scroll_into_view_if_needed()
            await check(str(width)+'px no horizontal overflow',not await page.evaluate('document.documentElement.scrollWidth>innerWidth'))
            await page.screenshot(path=str(out/('offer-'+str(width)+'.png')))
        last=await page.locator('[data-mm-matrix]').evaluate('(el)=>{const m=JSON.parse(el.textContent),r=m.v.at(-1);return {id:r[0],options:m.n.map((_,i)=>m.o[i][r[i+1]])};}')
        await page.locator('[data-pk-slot="0"]').click()
        await page.locator('[data-mm-filter="Leggings"]').click()
        await page.locator('[data-mm-product]').click()
        await page.locator('[data-mm-reset]').click()
        for i,value in enumerate(last['options']):
            await page.locator('[data-mm-axis="'+str(i)+'"]').filter(has_text=re.compile('^'+re.escape(value)+'$')).click()
        await page.locator('[data-pk-confirm]').get_by_text('Update Bundle',exact=True).wait_for(timeout=20000)
        await page.locator('[data-pk-confirm]').click()
        slot_text=await page.locator('[data-pk-slot="0"]').inner_text()
        await check('Variant beyond 250 is verified by Shopify and selectable',all(x in slot_text for x in last['options']))
        await page.locator('[data-mixmatch]').scroll_into_view_if_needed()
        await page.screenshot(path=str(out/'mobile-offer.png'))
        result={'url':page.url,'checks':checks,'widget':await page.locator('[data-mixmatch]').inner_text(),'overflow':await page.evaluate('document.documentElement.scrollWidth>innerWidth'),'errors':errors}
        (out/'initial.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=True))
        original_context=await browser.new_context(viewport={'width':390,'height':844})
        original=await original_context.new_page();original_errors=[]
        original.on('pageerror',lambda e:original_errors.append(str(e)))
        await original.goto('https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs',wait_until='domcontentloaded',timeout=90000)
        await original.wait_for_timeout(1500)
        (out/'baseline-check.json').write_text(json.dumps({'originalPageErrors':original_errors},indent=2))
        print(json.dumps({'originalPageErrors':original_errors}))
        await browser.close()
if __name__=='__main__':asyncio.run(main())
