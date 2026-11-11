"""Read-only rendered Amazon two-pack verification; no clicks or writes."""
from pathlib import Path
from datetime import datetime, timezone
import json,re,hashlib
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
prior=json.loads((HERE.parents[2]/'v7-shopify/preset-addition/research/two-and-singles.json').read_text(encoding='utf-8'))
def js_value(html,key):
    m=re.search('"'+key+r'"\s*:\s*',html)
    if m:
        try:return json.JSONDecoder().raw_decode(html[m.end():])[0]
        except ValueError:pass

rows=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    c=b.new_context(viewport={'width':1440,'height':1000},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36')
    page=c.new_page()
    for preset in prior['two_pack']['recommended_four_presets']:
        for size,child in preset['child_asins_by_size'].items():
            row={'preset_id':preset['id'],'supplier_colour':preset['supplierLabel'],'supplier_size':size,'asin':child['asin'],'url':child['url'],'current_child_verified':False}
            try:
                resp=page.goto(child['url'],wait_until='domcontentloaded',timeout=45000)
                page.wait_for_timeout(650)
                row.update(page.evaluate('''()=>({title:document.querySelector('#productTitle')?.textContent.trim(),selected:[...document.querySelectorAll('[id^="inline-twister-row-"]')].map(e=>({id:e.id,label:e.querySelector('[id^="inline-twister-expander-header-"]')?.innerText})),availability:document.querySelector('#availability')?.innerText,price:document.querySelector('#corePrice_feature_div .a-offscreen')?.innerText || document.querySelector('#corePriceDisplay_desktop_feature_div .a-offscreen')?.innerText,features:document.querySelector('#feature-bullets')?.innerText,details:document.querySelector('#detailBullets_feature_div')?.innerText})'''))
                html=page.content(); catalog=js_value(html,'dimensionValuesDisplayData') or {}
                row.update(http_status=resp.status,final_url=page.url,current_dimensions=catalog.get(child['asin']),catalog=catalog,html_sha256=hashlib.sha256(html.encode()).hexdigest())
                row['current_child_verified']=bool(row.get('title') and row.get('current_dimensions') and size in row['current_dimensions'] and preset['supplierLabel'] in row['current_dimensions'])
                if not row.get('title'):row['page_summary']=page.locator('body').inner_text()[:300]
            except Exception as error:row['error']=str(error)[:400]
            rows.append(row)
            print(json.dumps({k:row.get(k) for k in ['asin','title','current_dimensions','availability','current_child_verified','error','page_summary']}),flush=True)
    b.close()
(HERE/'two-pack-browser.json').write_text(json.dumps({'captured_at_utc':datetime.now(timezone.utc).isoformat(),'mode':'Read-only; no cart/account or supplier writes','children':rows},indent=2)+'\n',encoding='utf-8',newline='\n')
