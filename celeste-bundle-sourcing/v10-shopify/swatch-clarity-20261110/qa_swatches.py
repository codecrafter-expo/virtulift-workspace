"""Check preset clarity without changing dimensions, colours or behavior."""
import json
import sys
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa'
URL = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
MEASURE = """()=>[...document.querySelectorAll('.v10-presets-grid,.v10-preset,.v10-preset-swatches,.v10-preset-swatches i,.v10-preset-title')].map(e=>{
 const r=e.getBoundingClientRect(),s=getComputedStyle(e);
 return {tag:e.className||e.tagName,width:r.width,height:r.height,left:r.left,top:r.top,
 color:s.backgroundColor,border:s.borderTopWidth,gap:s.gap,font:s.fontSize};
})"""

def main():
 OUT.mkdir(exist_ok=True)
 results = []
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='msedge',headless=True)
  context=browser.new_context(viewport={'width':393,'height':852},user_agent=UA,has_touch=True,is_mobile=True,service_workers='block')
  page=context.new_page()
  page.goto(URL,wait_until='domcontentloaded',timeout=90000)
  page.wait_for_selector('button[data-v10-preset]',timeout=60000)
  assert str(page.evaluate('window.Shopify.theme.id'))=='147176914995'
  assert page.evaluate('window.Shopify.theme.role')=='unpublished'
  for selector in ['#shopify-pc__banner__btn-decline:visible','[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
   page.add_locator_handler(page.locator(selector).first,lambda loc:loc.evaluate('(e)=>e.click()'))
  if '--deployed' in sys.argv:
   for tier in [2,3]:
    page.locator(f'label.v10-offer-option:has(input[data-v10-offer-choice="{tier}"])').click()
    page.locator('button[data-v10-preset]').nth(1).click()
    page.wait_for_function("()=>[...document.querySelectorAll('.v10-preset-swatches i')].every(e=>getComputedStyle(e).borderTopWidth==='0px')")
    page.locator('[data-v10-presets]').screenshot(path=str(OUT/f'draft-mobile-tier-{tier}.png'))
   ROOT.joinpath('deployed-validation.json').write_text(json.dumps({'themeId':147176914995,'role':'unpublished','servedCssVerifiedWithoutInjection':True,'tiers':[2,3],'dotBorder':'0px','botLabel':'CelesteQAbot'},indent=2)+'\n',newline='\n')
   browser.close()
   print('PASS: deployed draft serves border-free dots without test overrides')
   return
  original = ROOT.joinpath('before/clx-v10-presets.css').read_text()
  revised = ROOT.joinpath('after/clx-v10-presets.css').read_text()
  test_style=page.add_style_tag(content=original)
  test_style.evaluate('(e)=>document.body.appendChild(e)')
  for width,height in [(393,852),(430,932),(1440,1000)]:
   page.set_viewport_size({'width':width,'height':height})
   for tier in [1,2,3]:
    page.locator(f'label.v10-offer-option:has(input[data-v10-offer-choice="{tier}"])').click()
    page.locator('button[data-v10-preset]').nth(1).click()
    host=page.locator('[data-v10-presets]')
    host.scroll_into_view_if_needed()
    test_style.evaluate('(e,css)=>e.textContent=css',original)
    page.wait_for_timeout(150)
    before=page.evaluate(MEASURE)
    host.screenshot(path=str(OUT/f'before-{width}-tier-{tier}.png'))
    test_style.evaluate('(e,css)=>e.textContent=css',revised)
    page.wait_for_timeout(150)
    after=page.evaluate(MEASURE)
    assert len(before)==len(after)
    for a,b in zip(before,after):
     for key in ['width','height','left','top','color','gap','font']:
      assert a[key]==b[key], (width,tier,key,a,b)
    assert len(page.locator('button[data-v10-preset]').all())==4
    assert page.locator('.v10-preset-swatches i').count()==tier*2*4
    assert all(x['border']=='0px' for x in after if x['tag']=='I'), after
    assert len(set(round(x['top'],1) for x in after if 'v10-preset ' in x['tag'] or x['tag']=='v10-preset'))==1
    host.screenshot(path=str(OUT/f'after-{width}-tier-{tier}.png'))
    for button in page.locator('button[data-v10-preset]').all():
     button.click()
     assert button.get_attribute('aria-pressed')=='true'
    results.append({'width':width,'tier':tier,'dimensionsPositionsColorsFontsUnchanged':True,'allFourSelectionsWork':True,'dotBorder':'0px','dotDiameter':next(x['width'] for x in after if x['tag']=='I')})
  browser.close()
 ROOT.joinpath('validation.json').write_text(json.dumps({'draftThemeId':147176914995,'botLabel':'CelesteQAbot','noCartOrCheckout':True,'checks':results},indent=2)+'\n',newline='\n')
 print('PASS:',len(results),'layouts; exact geometry and fill colours preserved; all presets selectable')
if __name__=='__main__': main()
