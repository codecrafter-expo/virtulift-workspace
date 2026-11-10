from pathlib import Path
import json,sys,re
from urllib.parse import urlparse
import celeste_qa_ua
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'compact-refinement'))
from qa_refinement import main_gallery, UA, dismiss
out=Path(__file__).resolve().parent/'qa'
out.mkdir(exist_ok=True)
access=json.loads((ROOT/'access.private.json').read_text(encoding='utf-8-sig'))
url=access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
rows=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge',headless=True)
 context=browser.new_context(viewport={'width':393,'height':852},user_agent=UA,service_workers='block')
 def guard(route):
  req=route.request
  path=urlparse(req.url).path
  if re.search(r'/cart(?:[/.]|$)',path) and req.method not in ['GET','HEAD','OPTIONS'] or re.search(r'/checkouts?(?:[/.]|$)',path) and req.resource_type=='document':route.abort()
  else:route.continue_()
 context.route('**/*',guard)
 page=context.new_page()
 page.goto(url,wait_until='domcontentloaded',timeout=90000)
 page.wait_for_selector('.v10-pair-gallery-arrow',timeout=45000)
 dismiss(page)
 page.add_style_tag(content='[data-clc-modal],#PBarNextFrame,#shopify-preview-bar,shopify-preview-bar,iframe#preview-bar-iframe{visibility:hidden!important}')
 for width in [320,393,1440]:
  page.set_viewport_size({'width':width,'height':900})
  page.wait_for_timeout(300)
  tabs=page.locator('.pdp-cross-sell-tab')
  for i in range(tabs.count()):
   page.locator('[data-clc-modal][data-open="true"] [data-clc-close]').evaluate_all('es=>es.forEach(e=>e.click())')
   tabs.nth(i).click(force=True)
   scroller=page.locator('.pdp-cross-sell-pane.is-active .pdp-cross-sell-scroller')
   scroller.evaluate('e=>e.scrollLeft=0')
   page.wait_for_timeout(250)
   row=scroller.evaluate('e=>{const r=e.getBoundingClientRect(),c=e.querySelector(".pdp-cross-sell-card"),s=getComputedStyle(e);return {firstCardLeft:c.getBoundingClientRect().left,scrollerLeft:r.left,inset:c.getBoundingClientRect().left-r.left,paddingLeft:s.paddingLeft,paddingRight:s.paddingRight,scrollPaddingLeft:s.scrollPaddingLeft,cardWidth:c.getBoundingClientRect().width,pageOverflow:document.documentElement.scrollWidth>innerWidth}}')
   row.update(width=width,tab=i)
   if width<768:
    assert row['inset']==16 and row['cardWidth']==156,row
    scroller.evaluate('e=>e.scrollLeft=170')
    page.wait_for_timeout(250)
    row['scrolled']=scroller.evaluate('e=>e.scrollLeft>0')
    scroller.evaluate('e=>e.scrollLeft=0')
    page.wait_for_timeout(250)
    row['insetAfterReturn']=scroller.evaluate('e=>e.querySelector(".pdp-cross-sell-card").getBoundingClientRect().left-e.getBoundingClientRect().left')
    assert row['scrolled'] and row['insetAfterReturn']==16,row
   assert not row['pageOverflow'],row
   rows.append(row)
  if width in [393,1440]:
   assert main_gallery(page)==json.loads((ROOT/'compact-refinement/main-gallery-before.json').read_text(encoding='utf-8'))[str(width)]
  tabs.first.click(force=True)
  page.locator('.pdp-cross-sell-section').screenshot(path=str(out/f'cross-sell-{width}.png'))
 browser.close()
(out.parent/'cross-sell-qa.json').write_text(json.dumps({'results':rows,'main_gallery_unchanged':True,'cart_writes_blocked':True},indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(rows))
