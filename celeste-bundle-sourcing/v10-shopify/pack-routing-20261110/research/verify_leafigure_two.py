"""Read-only supplied Leafigure pocketed two-pack audit. No account/cart writes."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib,sys
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
BASE='https://www.amazon.com/dp/'
REF='B0D6B1PGNH'
def js_value(html,key):
    m=re.search('"'+key+r'"\s*:\s*',html)
    if m:
        try:return json.JSONDecoder().raw_decode(html[m.end():])[0]
        except ValueError:pass

def capture(page,asin,full=False):
    r=page.goto(BASE+asin+'?th=1&psc=1',wait_until='domcontentloaded',timeout=45000)
    page.wait_for_timeout(700)
    html=page.content()
    rec=page.evaluate('''()=>({title:document.querySelector('#productTitle')?.textContent.trim(),selected:[...document.querySelectorAll('[id^="inline-twister-row-"]')].map(e=>({id:e.id,label:e.querySelector('[id^="inline-twister-expander-header-"]')?.innerText})),availability:document.querySelector('#availability')?.innerText,price:document.querySelector('#corePrice_feature_div .a-offscreen')?.innerText || document.querySelector('#corePriceDisplay_desktop_feature_div .a-offscreen')?.innerText,details:document.querySelector('#detailBullets_feature_div')?.innerText})''')
    catalog=js_value(html,'dimensionValuesDisplayData') or {}
    rec.update(asin=asin,url=page.url,http_status=r.status,captured_at_utc=datetime.now(timezone.utc).isoformat(),current_dimensions=catalog.get(asin),html_sha256=hashlib.sha256(html.encode()).hexdigest())
    if full:
        rec.update(catalog=catalog,variationValues=js_value(html,'variationValues'),dimensions=js_value(html,'dimensions'))
        text=page.locator('body').inner_text();start=text.find('Product details')
        rec['product_details_excerpt']=text[start:start+5200] if start>=0 else text[:500]
        rec['all_body_text']=text
        page.locator('#imgTagWrapperId').screenshot(path=str(HERE/'leafigure-two-main.png'))
        (HERE/'leafigure-two-family.html').write_text(html,encoding='utf-8')
    return rec

with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    c=b.new_context(viewport={'width':1440,'height':1000},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36')
    page=c.new_page()
    family=capture(page,REF,True)
    (HERE/'leafigure-two-family.json').write_text(json.dumps(family,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:family[k] for k in ['title','selected','dimensions']},indent=2),flush=True)
    if '--children' in sys.argv:
        config=json.loads((HERE/'leafigure-two-targets.json').read_text())
        rows=[]
        for target in config:
            try:
                rec=capture(page,target['asin']);rec['expected']=target
                rec['current_child_verified']=bool(rec.get('title') and rec.get('current_dimensions')==target['dimensions'])
            except Exception as error:rec={**target,'current_child_verified':False,'error':str(error)[:300]}
            rows.append(rec)
            (HERE/'leafigure-two-children.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8',newline='\n')
            print(json.dumps({k:rec.get(k) for k in ['asin','current_dimensions','availability','price','current_child_verified','error']}),flush=True)
    b.close()
