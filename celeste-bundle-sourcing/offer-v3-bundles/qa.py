from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge')
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for width in [320,390,768,1440]:
  page.set_viewport_size({'width':width,'height':900});page.goto('http://127.0.0.1:8774/')
  page.screenshot(path=str(root/f'qa-top-{width}.png'))
  for tier,count,price in [(0,2,'$109.99'),(1,4,'$159.00'),(2,6,'$189.00')]:
   page.locator(f'[data-tier="{tier}"]').click()
   assert page.locator('.purchase > .stepheading').count()==0
   assert page.locator('.gift.locked').count()==2-tier
   assert page.locator('.gift-plus').count()==2
   assert page.locator('.gift-lock').count()==2-tier
   if tier:
    assert page.locator('#salecompare').inner_text()==['','$219.98','$329.97'][tier]
    assert ['','SAVE $60.98','SAVE $140.97'][tier] in page.locator('#salesaving').inner_text()
   else:assert page.locator('#salecompare').is_hidden()
   assert page.locator('.gift').evaluate_all('(els)=>Math.max(...els.map(e=>e.getBoundingClientRect().top))-Math.min(...els.map(e=>e.getBoundingClientRect().top))<1')
   assert page.locator('.offer').evaluate_all('(els)=>els.every(e=>e.querySelector(".offercopy").getBoundingClientRect().right<=e.querySelector(".offerprice").getBoundingClientRect().left)')
   assert page.locator('.pair').count()==count
   assert page.locator('.pair-swatches:visible').count()==count
   assert page.locator('.free-tag').count()==count//2
   assert page.locator('.color-editor').is_hidden()
   assert page.locator('#offers img').evaluate_all("els=>els.every(el=>el.src.endsWith('leggings-model-cutout.png'))")
   positions=page.locator('.pair').evaluate_all('(els)=>els.map(e=>({top:e.getBoundingClientRect().top,index:+e.dataset.index}))')
   assert positions[0]['index']==0 and positions[1]['index']==count//2,positions
   assert positions[0]['top']==positions[1]['top'],positions
   for i in range(count):page.locator(f'[data-paircolor="{i},{i%6}"]').click()
   page.locator('[data-fit="size"][data-value="Medium"]').click()
   page.locator('#add').click()
   assert page.locator('#cartlines .cartline').count()==count
   assert page.locator('#carttotal').inner_text()==price
   page.locator('#closecart').click()
   page.locator('#customizer').scroll_into_view_if_needed()
   page.screenshot(path=str(root/f'qa-selector-{width}-{count}.png'))
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
   page.wait_for_function('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
  page.locator('#offers').scroll_into_view_if_needed();page.screenshot(path=str(root/f'qa-offers-{width}.png'))
 page.locator('#reset').click()
 page.locator('#samefit').uncheck()
 page.locator('[data-edit="0"]').first.click()
 page.locator('[data-fit="size"][data-value="Small"]').click()
 page.locator('[data-edit="2"]').first.click()
 page.locator('[data-fit="size"][data-value="Large"]').click()
 assert page.evaluate("pairs[0].size==='Small' && pairs[2].size==='Large'")
 page.locator('[data-guide="size"]').click();assert page.locator('#guide').is_visible();page.locator('#closeguide').click()
 page.locator('[data-guide="length"]').click();assert page.locator('#guide').is_visible();page.locator('#closeguide').click()
 page.locator('[data-pairview="0,3"]').click();assert 'stretch-pose' in page.locator('[data-index="0"] .pairphoto img').get_attribute('src')
 page.locator('[data-paircolor="0,4"]').click();assert 'army-green/walking' in page.locator('[data-index="0"] .pairphoto img').get_attribute('src')
 page.locator('#menu').click();page.locator('#navigation a[href="#customizer"]').click();assert not page.locator('#navigation').is_visible()
 page.locator('#mobile').click();assert page.locator('body').evaluate('e=>e.classList.contains("mobile")')
 assert not errors,errors
 browser.close()
print('PASS: all offers, paid/free rows, per-pair colors, mixed fit, cart totals, guides and image controls at 320/390/768/1440; no overflow or JS errors.')
