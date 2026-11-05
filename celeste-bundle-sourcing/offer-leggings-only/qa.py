from pathlib import Path
from playwright.sync_api import sync_playwright
import json
out=Path(__file__).parent
with sync_playwright() as p:
 browser=p.chromium.launch(channel="msedge")
 page=browser.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
 for width in [320,390,1440]:
  page.set_viewport_size({'width':width,'height':900});page.goto('http://127.0.0.1:8773/')
  for tier,count,price in [(0,2,'$109.99'),(1,4,'$159.00'),(2,6,'$189.00')]:
   page.locator(f'[data-tier="{tier}"]').click()
   assert page.locator('.pair').count()==count
   layout=page.locator('#pairs').evaluate('(el)=>({width:el.clientWidth,scroll:el.scrollWidth,tops:Array.from(el.children).map(c=>c.getBoundingClientRect().top)})')
   assert layout['scroll']<=layout['width'],layout
   assert max(layout['tops'])-min(layout['tops'])<1,layout
   assert page.locator('.free-tag').count()==count//2
   page.locator('[data-fit="size"][data-value="M"]').click()
   page.locator('[data-fit="length"]').first.click()
   for i in range(count):
    page.locator(f'.pairtitle[data-pair="{i}"]').click()
    page.locator(f'[data-color="{i%6}"]').click()
   page.locator('#add').click()
   assert page.locator('#cartlines .cartline').count()==count
   assert page.locator('#carttotal').inner_text()==price
   page.locator('#closecart').click()
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.locator('#offers').scroll_into_view_if_needed()
  page.screenshot(path=str(out/f'qa-{width}.png'))
  assert page.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
 assert not errors,errors
 browser.close()
print('PASS: 3 tiers at 320px, 390px and 1440px; all pair cards fit one row without scrolling; quantities, free labels, colors, fit, cart totals, no overflow, images and JS errors.')

