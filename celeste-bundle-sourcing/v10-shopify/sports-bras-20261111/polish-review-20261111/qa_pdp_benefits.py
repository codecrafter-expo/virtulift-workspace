"""Isolated V10 benefit layout QA; no storefront requests or cart mutations."""
from pathlib import Path
import json
import celeste_qa_ua  # noqa:F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa-pdp-benefits'
OUT.mkdir(exist_ok=True)
markup=(ROOT/'pdp-benefits-markup.html').read_text(encoding='utf-8')
css=(ROOT/'pdp-benefits.css').read_text(encoding='utf-8').replace('{{ section.id }}','fixture')
existing=(ROOT.parent.parent/'after/snippets/clx-v10-opening.liquid').read_text(encoding='utf-8').replace('{{ section.id }}','fixture')
html='''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;background:#fff;font-family:Arial,sans-serif;color:#111}
.fixture{max-width:480px;width:100%;margin:0 auto;padding:24px 16px}
h1{font-size:20px;line-height:1.25;margin:0 0 8px}p{font-size:14px;line-height:1.45;margin:0 0 14px}
.next{font-size:15px;color:#07594b;border-top:1px solid #ddd;margin-top:18px;padding-top:18px}
</style>'''+existing+css+'''</head><body><main id="MainContent"><section id="shopify-section-fixture" class="clx-v10 clx-sqp fixture">
<h1>High-Waisted Tummy Control Leggings</h1><p>A soft, high waisted fit that moves with you.</p>'''+markup+'''
<div class="next">Select Offer</div></section></main></body></html>'''
(OUT/'preview.html').write_text(html,encoding='utf-8')
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    for width in [320,393,430,1440]:
        page=browser.new_page(viewport={'width':width,'height':550},device_scale_factor=1)
        page.route('**/*',lambda route: route.abort())
        page.set_content(html)
        m=page.locator('.v10-product-benefits').evaluate('''el=>{
            let box=el.getBoundingClientRect();return{viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,
            columns:getComputedStyle(el).gridTemplateColumns,box:{left:box.left,right:box.right,width:box.width},
            rows:[...el.children].map(li=>{let s=li.querySelector('.clx-sq-benefit-text'),i=li.querySelector('svg'),r=li.getBoundingClientRect(),ir=i.getBoundingClientRect(),sr=s.getBoundingClientRect(),cs=getComputedStyle(s),range=document.createRange();range.selectNodeContents(s);let tr=range.getBoundingClientRect();return{label:s.textContent,x:r.x,y:r.y,width:r.width,labelLeft:sr.left,labelRight:tr.right,cellRight:r.right,textWidth:tr.width,fontSize:cs.fontSize,lineHeight:cs.lineHeight,labelHeight:sr.height,whiteSpace:cs.whiteSpace,iconWidth:ir.width,iconColour:getComputedStyle(i).color,iconStroke:getComputedStyle(i).stroke}})}
        }''')
        for r in m['rows']:
            assert r['whiteSpace']=='nowrap',r
            assert abs(r['labelHeight']-float(r['lineHeight'].replace('px','')))<1,r
            assert r['labelRight']<=r['cellRight']+0.5,r
            assert float(r['fontSize'].replace('px',''))>=11.5,r
            assert r['iconColour']=='rgb(0, 147, 112)' and r['iconStroke']=='rgb(0, 147, 112)',r
        assert m['documentWidth']==width,m
        assert len(set(round(r['y'],1) for r in m['rows']))==2,m
        assert m['rows'][0]['y']==m['rows'][1]['y'],m
        assert m['rows'][2]['y']==m['rows'][3]['y'],m
        page.locator('.fixture').screenshot(path=str(OUT/f'pdp-benefits-{width}.png'))
        results.append({'width':width,'passed':True,**m})
        page.close()
    browser.close()
report={'passed':True,'mode':'isolated local responsive component with existing V10 opening CSS; Arial fallback; zero storefront requests',
        'source':'actual staged benefit markup/CSS','cases':results}
(OUT/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'passed':True,'viewports':[r['width'] for r in results],'report':str(OUT/'results.json')}))
