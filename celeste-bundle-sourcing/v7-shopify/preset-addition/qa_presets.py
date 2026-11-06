"""Read-only bot-tagged V7 preset QA; never submits cart or checkout."""
from pathlib import Path
import json,re
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa';OUT.mkdir(exist_ok=True)
data=json.loads((ROOT/'presets.json').read_text(encoding='utf-8'))
URL=json.loads((ROOT/'access.private.json').read_text())['url']
R={'checks':[],'blocked_writes':[],'errors':[]}
def check(name,ok,detail=None):
 R['checks'].append({'name':name,'passed':bool(ok),'detail':detail})
 (OUT/'results.json').write_text(json.dumps(R,indent=2),encoding='utf-8')
 print(('PASS ' if ok else 'FAIL ')+name,flush=True)
def dismiss(page):
 for selector in ['[data-clc-close]:visible','#shopify-pc__banner__btn-decline:visible']:
  nodes=page.locator(selector)
  if nodes.count():nodes.first.click(force=True)
def colours(page):
 return page.locator('[data-v7-group]:visible [data-clx-picked]').all_text_contents()
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge',headless=True)
 context=browser.new_context(viewport={'width':393,'height':852},service_workers='block',user_agent='Mozilla/5.0 Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
 def guard(route):
  req=route.request
  if req.method!='GET' and re.search(r'/(cart|checkout)',req.url):R['blocked_writes'].append(req.url.split('?')[0]);route.abort()
  else:route.continue_()
 context.route('**/*',guard)
 page=context.new_page();page.on('pageerror',lambda e:R['errors'].append(str(e)))
 page.goto(URL,wait_until='domcontentloaded',timeout=90000)
 page.locator('[data-v7-presets]').wait_for(timeout=45000);page.wait_for_timeout(2000);dismiss(page)
 check('V7-only preset component present',page.locator('.clx-v7 [data-v7-presets]').count()==1 and page.locator('.clx-v8').count()==0)
 pos=page.locator('[data-v7-presets]').evaluate('e=>({previous:e.previousElementSibling?.className,next:e.nextElementSibling?.dataset.v7Group})')
 check('Exactly between prompt and first pair', 'clx-pair__prompt' in pos['previous'] and pos['next']=='1',pos)
 # Select the same shared fit controls the original V7 UI uses.
 for position,value in [('2','Full Length'),('3','M')]:
  button=page.locator(f'.pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible')
  if button.count():button.first.click()
 fit=lambda:page.locator('.pdp-option-selector.active[data-option-position="2"],.pdp-option-selector.active[data-option-position="3"]').evaluate_all('es=>es.map(e=>[e.dataset.optionPosition,e.dataset.optionValue])')
 before_fit=fit();check('Native size and length can be selected',len(before_fit)==2,before_fit)
 for tier,choices in data['tiers'].items():
  dismiss(page);page.locator(f'[data-v7-tier="{tier}"]').click()
  check(f'Tier {tier}: four presets',page.locator('button[data-v7-preset]').count()==4)
  for pack in choices:
   page.locator(f'button[data-v7-preset="{pack["id"]}"]').click();page.wait_for_timeout(150)
   check(pack['id']+': correct colours',colours(page)==pack['colors'],colours(page))
   check(pack['id']+': selected and fit preserved',page.locator(f'button[data-v7-preset="{pack["id"]}"]').get_attribute('aria-pressed')=='true' and fit()==before_fit)
 page.locator('[data-clx-card="free"][data-clx-colour="Hot Fudge"]').click();page.wait_for_timeout(150)
 check('Manual swatch customizes a preset',colours(page)[1]=='Hot Fudge' and page.locator('button[data-v7-preset][aria-pressed="true"]').count()==0)
 previous=colours(page)
 page.locator('[data-v7-tier="1"]').click();page.locator('[data-v7-tier="3"]').click()
 check('Offer switches retain custom pair choices',colours(page)==previous)
 for width in [393,320,1440]:
  page.set_viewport_size({'width':width,'height':1000 if width==1440 else 852});page.wait_for_timeout(250)
  for tier in [1,3]:
   page.locator(f'[data-v7-tier="{tier}"]').click()
   page.locator('button[data-v7-preset]').first.click();page.wait_for_timeout(250);dismiss(page)
   layout=page.locator('[data-v7-presets]').evaluate('e=>({width:e.getBoundingClientRect().width,overflow:document.documentElement.scrollWidth>innerWidth+1,cards:[...e.querySelectorAll("button")].map(b=>({w:b.getBoundingClientRect().width,x:b.getBoundingClientRect().x,y:b.getBoundingClientRect().y,overflow:b.scrollWidth>b.clientWidth+1}))})')
   check(f'{width}px tier{tier}: fits in two equal columns',not layout['overflow'] and all(not c['overflow'] for c in layout['cards']) and abs(layout['cards'][0]['w']-layout['cards'][1]['w'])<1,layout)
   page.locator('.clx-pair__prompt').evaluate('e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-100)');page.wait_for_timeout(150)
   page.add_style_tag(content='#PBarNextFrame,#shopify-preview-bar,shopify-preview-bar,iframe#preview-bar-iframe{visibility:hidden!important}')
   page.screenshot(path=str(OUT/f'v7-{width}-tier{tier}.png'))
 check('Four details accordions preserved',page.locator('[data-clx-product-details] details').count()==4)
 # Existing theme apps may post cart attributes on load. The guard aborts these.
 check('No add-to-cart or checkout requests attempted',all('/cart/update.js' in url for url in R['blocked_writes']),{'blocked_background_cart_updates':len(R['blocked_writes']),'writes_sent':0})
 context.close();browser.close()
(ROOT/'qa-summary.json').write_text(json.dumps({'checks':R['checks'],'blocked_writes':len(R['blocked_writes']),'errors':R['errors']},indent=2),encoding='utf-8')
assert all(c['passed'] for c in R['checks']),[c['name'] for c in R['checks'] if not c['passed']]
