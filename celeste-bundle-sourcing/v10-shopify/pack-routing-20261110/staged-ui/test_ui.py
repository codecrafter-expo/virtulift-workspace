"""Local-only functional UI fixture. No Celeste or Amazon requests."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
roles=['paid','free','paid2','free2','paid3','free3']
cards=''.join(f'<article class="clx-pair__step"><div data-clx-strip="{r}">Gallery</div><b data-clx-picked="{r}"></b><div data-clx-rail><button data-clx-card="{r}">Old colour</button></div></article>' for r in roles)
html='<style>body{margin:0;font:14px Arial}.clx-v10{padding:16px}.clx-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}</style><section class="clx-v10"><div id="hero">Existing hero unchanged</div><div class="clx-pair" data-clx-pair><div data-v10-select-offer></div>'+cards+'</div><div class="pdp-length-option-block">Old length</div><div class="pdp-size-option-block">Old size</div><button data-clx-atc>Add To Bag</button></section>'
checks=[]
print('Starting local browser fixture',flush=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',timeout=10000)
    print('Browser opened',flush=True)
    page=browser.new_page(viewport={'width':393,'height':852})
    page.set_default_timeout(8000)
    page.set_content(html)
    page.add_style_tag(path=str(HERE.parent.parent/'src/clx-v10-presets.css'))
    page.add_style_tag(path=str(HERE/'clx-v10-pack-picker.css'))
    page.add_script_tag(path=str(HERE/'build/assets/clx-v10-pack-data.js'))
    page.add_script_tag(path=str(HERE/'clx-v10-pack-picker.js'))
    page.evaluate('''() => {window.picker=CelesteV10Presets.mount({root:document.querySelector('[data-clx-pair]'),section:document.querySelector('.clx-v10'),applyColours(c){window.photoAliases=c;}});picker.update(3);}''')
    assert page.locator('button[data-v10-preset]').count()==4
    page.locator('button[data-v10-preset="six-4"]').click()
    assert page.locator('[data-v10-pack-size]').all_text_contents()==['Small','Medium','Large','X-Large','XX-Large','3X-Large']
    assert page.locator('[data-clx-picked="free2"]').inner_text().lower()=='burgundy'
    page.locator('[data-v10-pack-size="3X-Large"]').click()
    assert page.evaluate('picker.selection().supplierSize')=='3X-Large'
    checks.append('Six-pack: four presets, literal supplier colour labels, six literal sizes')
    page.evaluate('picker.update(2)')
    assert page.locator('[data-v10-pack-size]').all_text_contents()==['Small','Medium','Large','X-Large','XX-Large']
    assert page.evaluate('picker.selection().supplierSize')==''
    page.locator('[data-v10-pack-size="Large"]').click()
    page.evaluate('picker.update(1)')
    assert page.locator('[data-v10-pack-size]').all_text_contents()==['Small-Medium','Large-X-Large','XX-Large']
    assert page.evaluate('picker.selection().supplierSize')==''
    assert page.evaluate('picker.selection().supplierLength')=='Regular'
    checks.append('Tier changes reset incompatible size; Leafigure uses grouped sizes and Regular length')
    for selector in ('.pdp-size-option-block','.pdp-length-option-block','.v10-pack-length'):
        assert not page.locator(selector).is_visible()
    assert page.locator('[data-clx-card]:disabled').count()==6
    assert not page.locator('[data-clx-rail]').first.is_visible()
    assert page.locator('[data-clx-strip]').count()==6
    assert page.locator('#hero').inner_text()=='Existing hero unchanged'
    checks.append('Legacy fit and colour controls disabled/hidden; gallery elements and main hero retained')
    bounds=page.locator('button[data-v10-preset]').evaluate_all('(nodes)=>nodes.map(n=>({y:n.getBoundingClientRect().y,right:n.getBoundingClientRect().right}))')
    assert len({r['y'] for r in bounds})==1 and max(r['right'] for r in bounds)<=393
    assert page.evaluate('document.documentElement.scrollWidth')==393
    page.set_viewport_size({'width':1440,'height':1000})
    assert page.evaluate('document.documentElement.scrollWidth')==1440
    checks.append('Four preset pills in one row at 393px; no page overflow at mobile or desktop width')
    browser.close()
result={'localFixtureOnly':True,'storefrontRequests':0,'checks':checks}
(HERE/'ui-test-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
