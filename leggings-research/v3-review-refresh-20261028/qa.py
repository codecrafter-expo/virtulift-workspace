import json, re, requests
from pathlib import Path
import celeste_qa_ua
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
URL='https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0'
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
original=requests.get(URL,headers={'User-Agent':UA},timeout=60).text
fr=json.loads((ROOT/'patch-fragments.json').read_text())
patched=original
for old,new in [('      // Dynamic CSV selection:',fr['config']+'\n      // Dynamic CSV selection:'),(fr['sortOld'],fr['sortNew']),(fr['importAnchor'],fr['importPatch']+fr['importAnchor'])]:
    assert patched.count(old)==1, old
    patched=patched.replace(old,new)
section=re.compile(r'<section id="shopify-section-[^" ]*__celeste_product_reviews_KJRLBg".*?</section>',re.S)
assert section.search(original)
assert section.sub('',original)==section.sub('',patched), 'Change outside existing review section'
selected=json.loads((ROOT/'selected-reviews.json').read_text(encoding='utf-8'))
expected=[r['review_id'] for r in selected]
out=ROOT/'qa';out.mkdir(exist_ok=True)
results={'mode':'local response override; not a live deployment','onlyExistingReviewSectionChanged':True}
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    snapshots={}
    for mode,width,html in [('baseline',1440,original),('desktop',1440,patched),('mobile',390,patched)]:
        context=browser.new_context(viewport={'width':width,'height':1000})
        page=context.new_page()
        page.route(URL,lambda route:route.fulfill(status=200,content_type='text/html',body=html))
        page.goto(URL,wait_until='domcontentloaded',timeout=60000)
        page.wait_for_function("document.querySelectorAll('[data-cr-review]').length === 300",timeout=60000)
        cards=page.locator('[data-cr-review]')
        data=cards.evaluate_all('(els)=>els.map(e=>({id:e.dataset.reviewId,date:e.dataset.date,text:e.querySelector(".cr-body").textContent,images:[...e.querySelectorAll("img")].map(i=>i.src)}))')
        snapshots[mode]=data
        if mode!='baseline':
            assert [r['id'] for r in data[:10]]==expected
            assert all(r['date'].startswith('2026-') for r in data[:10])
            assert len(data)==300
            baseline={r['id']:r for r in snapshots['baseline']}
            retained=[r for r in data if r['id'] not in expected]
            assert len(retained)==290 and all(r==baseline[r['id']] for r in retained)
            section_el=page.locator('.section-celeste-product-reviews')
            section_el.scroll_into_view_if_needed()
            # Force lazy media loading for the selected cards during QA only.
            cards.evaluate_all('(els)=>els.slice(0,10).forEach(e=>e.querySelectorAll("img").forEach(i=>i.loading="eager"))')
            page.wait_for_function("[...document.querySelectorAll('[data-cr-review]')].slice(0,10).every(e=>[...e.querySelectorAll('img')].every(i=>i.complete&&i.naturalWidth>0))",timeout=60000)
            assert cards.locator('a[href*="amazon"]').count()==0
            page.screenshot(path=str(out/f'{mode}.png'))
            results[mode]={'count':len(data),'retainedUnchanged':len(retained),'firstTen':data[:10],'imageLoadPassed':True,'overflow':page.evaluate('document.documentElement.scrollWidth>innerWidth')}
        context.close()
    browser.close()
(out/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:({'count':v['count'],'retainedUnchanged':v['retainedUnchanged'],'imageLoadPassed':v['imageLoadPassed'],'overflow':v['overflow']} if isinstance(v,dict) else v) for k,v in results.items()}))
