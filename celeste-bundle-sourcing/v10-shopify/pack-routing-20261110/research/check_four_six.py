"""Read-only public Amazon source check; never adds to cart or changes an account."""
from pathlib import Path
from datetime import datetime, timezone
import json, re
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
prior = json.loads((ROOT / 'v7-shopify/preset-addition/research/four-and-six.json').read_text(encoding='utf-8'))
records = []

def embedded(html, key):
    match = re.search('"' + key + r'"\s*:\s*', html)
    if not match: return None
    try: return json.JSONDecoder().raw_decode(html[match.end():])[0]
    except (ValueError, TypeError): return None

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='msedge')
    context = browser.new_context(viewport={'width':1440,'height':1000})
    page = context.new_page()
    for kind, supplier in prior['suppliers'].items():
        for preset in supplier['recommendedPresets']:
            row = {'supplier':kind,'presetId':preset['id'],'requestedUrl':preset['sourceUrl'],
                   'checkedAtUtc':datetime.now(timezone.utc).isoformat()}
            try:
                response = page.goto(preset['sourceUrl'],wait_until='domcontentloaded',timeout=35000)
                page.wait_for_timeout(1200)
                button = page.get_by_role('button',name='Continue shopping',exact=False)
                if button.count():
                    button.first.click(); page.wait_for_timeout(1600)
                html=page.content()
                row.update(page.evaluate('''() => ({url:location.href,title:document.title,selectedAsin:document.querySelector('#ASIN')?.value, selectors:[...document.querySelectorAll('[id^="variation_"], [id^="inline-twister"]')].map(e=>({id:e.id,text:e.innerText})),image:document.querySelector('#landingImage')?.src})'''))
                row.update({'httpStatus':response.status if response else None,
                            'variationValues':embedded(html,'variationValues'),
                            'dimensionValuesDisplayData':embedded(html,'dimensionValuesDisplayData'),
                            'bodyText':page.locator('body').inner_text()[:40000]})
            except Exception as exc: row['error']=str(exc)
            records.append(row)
            (HERE/'four-six-current-evidence.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
            print(json.dumps({'preset':row['presetId'],'title':row.get('title'),'asin':row.get('selectedAsin'),'children':len(row.get('dimensionValuesDisplayData') or {}),'error':row.get('error')}),flush=True)
    browser.close()
