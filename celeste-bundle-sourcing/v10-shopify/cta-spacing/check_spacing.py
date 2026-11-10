from pathlib import Path
import json,sys,re
from urllib.parse import urlparse
import celeste_qa_ua
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'compact-refinement'))
from qa_refinement import main_gallery, UA, dismiss
out=ROOT/'qa'/'cta-spacing'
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
  page.wait_for_timeout(400)
  row=page.evaluate('''()=>{const eta=document.querySelector('.clx-ship__eta'),cta=document.querySelector('[data-clx-atc]');const box=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return {tag:e.tagName,classes:e.className,y:r.y,bottom:r.bottom,height:r.height,marginTop:s.marginTop,marginBottom:s.marginBottom,paddingTop:s.paddingTop,paddingBottom:s.paddingBottom}};return {gap:cta.getBoundingClientRect().top-eta.getBoundingClientRect().bottom,eta:box(eta),shipping:box(eta.parentElement),cta:box(cta),form:box(cta.parentElement),ctaBlock:box(cta.closest('.main-product__block')),subtitle:[...document.querySelectorAll('.clx-sq-body')].map(e=>e.innerText),overflow:document.documentElement.scrollWidth>innerWidth,trustBelowButton:document.querySelector('.v10-atc-trust').getBoundingClientRect().top>=cta.getBoundingClientRect().bottom}}''')
  row['width']=width
  if width in [393,1440]:row['main_gallery_unchanged']=main_gallery(page)==json.loads((ROOT/'compact-refinement/main-gallery-before.json').read_text(encoding='utf-8'))[str(width)]
  rows.append(row)
  page.locator('[data-clc-modal][data-open="true"] [data-clc-close]').evaluate_all('es=>es.forEach(e=>e.click())')
  page.locator('.clx-ship__eta').scroll_into_view_if_needed()
  page.evaluate("()=>window.scrollBy(0,-160)")
  page.screenshot(path=str(out/f'{sys.argv[1]}-{width}.png'))
 browser.close()
(out/f'{sys.argv[1]}.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
