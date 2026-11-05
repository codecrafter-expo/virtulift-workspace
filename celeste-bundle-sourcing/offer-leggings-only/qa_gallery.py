from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge')
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8773/')
 assert page.evaluate("Array.from({length:6},(_,i)=>image(i)).every(src=>src.endsWith('/walking.png'))")
 assert page.locator('#offers img').evaluate_all("els=>els.every(el=>el.src.endsWith('/leggings-model-cutout.png'))")
 assert page.locator('.pairphoto img').evaluate_all("els=>els.every(el=>el.src.endsWith('/walking.png'))")
 for width in (320,390,1440):
  page.set_viewport_size({'width':width,'height':900})
  for color in range(6):
   page.locator(f'[data-gallery="{color}"]').click()
   assert page.locator('#hero').get_attribute('src').endswith('/walking.png')
   assert page.locator('[data-view]').count()==8
   for view in range(8):
    page.locator(f'[data-view="{view}"]').click()
    page.wait_for_function('document.querySelector("#hero").complete && document.querySelector("#hero").naturalWidth > 0')
    assert page.locator(f'[data-view="{view}"]').get_attribute('aria-pressed')=='true'
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.locator('[data-view="0"]').click()
  page.locator('.gallery').scroll_into_view_if_needed()
  page.screenshot(path=str(root/f'gallery-qa-{width}.png'))
 assert not errors,errors
 browser.close()
print('PASS: 48 gallery views at 320, 390 and 1440 px; no broken heroes, overflow or JS errors')
