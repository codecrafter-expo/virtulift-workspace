"""Isolated local responsive QA for V10 under-ATC assurances; no Shopify requests."""
from pathlib import Path
import json, re
import celeste_qa_ua  # noqa:F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa-pdp'
OUT.mkdir(exist_ok=True)
markup=(ROOT/'pdp-assurances-markup.html').read_text(encoding='utf-8')
css=(ROOT/'pdp-assurances.css').read_text(encoding='utf-8')
html='''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;background:white;color:#17201e;font-family:Arial,sans-serif}
.fixture{width:100%;max-width:480px;padding:20px 16px;margin:0 auto}
[data-clx-atc]{width:100%;height:52px;border:0;border-radius:5px;background:#07594b;color:white;font:700 16px Arial}
.context-title{font:600 15px Arial;color:#07594b;margin:0 0 16px}
.context-eta{font:13px Arial;padding:14px 0;margin:0 0 12px;text-align:center;border-block:1px dashed #ccc}
.context-next{border-top:1px solid #ddd;margin-top:24px;padding-top:16px;font-size:15px;color:#07594b}
.fixture svg{color:#333!important;stroke:#333!important}
.clx-v10 .v10-atc-trust{display:grid;gap:8px;list-style:none;margin:12px 0 0;padding:0}
.clx-v10 .v10-atc-trust li{display:flex;align-items:center;gap:10px;margin:0;padding:0}
</style>'''+css+'''</head><body><main class="clx-v10 fixture">
<p class="context-title">Local V10 component preview</p>
<div class="context-eta">Free shipping on your order</div>
<button data-clx-atc>Add to Bag</button>'''+markup+'''
<div class="context-next">Product Highlights <span style="float:right">+</span></div>
</main></body></html>'''
(OUT/'preview.html').write_text(html,encoding='utf-8')
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(channel="chrome", headless=True)
    for width in [320,393,430,1440]:
        page=browser.new_page(viewport={'width':width,'height':700},device_scale_factor=1)
        page.set_content(html)
        measure=page.locator('.v10-atc-assurances').evaluate("""el => {
          const box=el.getBoundingClientRect(), rows=[...el.children].map(li=>{
            const r=li.getBoundingClientRect(), label=li.querySelector('span'), icon=li.querySelector('svg'), 
              s=getComputedStyle(label), ir=icon.getBoundingClientRect();
            return {width:r.width,x:r.x,y:r.y,height:r.height,label:label.innerText,lines:Math.round(label.clientHeight/parseFloat(s.lineHeight)),
              labelWidth:label.scrollWidth,available:r.width,icon:[ir.width,ir.height],colour:getComputedStyle(icon).color,stroke:getComputedStyle(icon).stroke};
          });
          return {columns:getComputedStyle(el).gridTemplateColumns,rows,documentWidth:document.documentElement.scrollWidth,viewport:innerWidth,
            buttonBottom:document.querySelector('[data-clx-atc]').getBoundingClientRect().bottom,top:box.top};
        }""")
        assert len(measure['rows'])==4
        assert measure['documentWidth']==width
        assert len(set(round(r['y'],1) for r in measure['rows']))==1
        assert max(r['width'] for r in measure['rows'])-min(r['width'] for r in measure['rows'])<1
        for r in measure['rows']:
            assert r['lines']==2, r
            assert r['labelWidth']<=r['available']+1, r
            assert r['icon']==[24,24], r
            assert r['colour']=='rgb(7, 89, 75)', r
            assert r['stroke']=='rgb(7, 89, 75)', r
        assert abs(measure['top']-measure['buttonBottom']-14)<1
        page.locator('.fixture').screenshot(path=str(OUT/f'pdp-assurances-{width}.png'))
        results.append({'width':width,'passed':True,**measure})
        page.close()
    browser.close()
report={'mode':'isolated local component; no Shopify rendering, add-to-cart or checkout validation',
        'source':'actual staged assurance markup and CSS','passed':True,'cases':results}
(OUT/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'passed':True,'viewports':[c['width'] for c in results],'report':str(OUT/'results.json')}))
