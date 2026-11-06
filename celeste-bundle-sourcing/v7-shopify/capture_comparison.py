"""Read-only reference capture; private preview URLs stay in ignored local files."""
from pathlib import Path
import json,re
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa'/'comparison';OUT.mkdir(parents=True,exist_ok=True)
urls=json.loads((ROOT/'comparison-access.private.json').read_text())
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    for site,url in urls.items():
        context=browser.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
        # Suppress reference-site marketing overlays only in this QA context.
        if site=='resilia':context.route(re.compile('zobi|klaviyo'),lambda route:route.abort())
        page=context.new_page();page.goto(url,wait_until='domcontentloaded',timeout=90000);page.wait_for_timeout(4000)
        page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe{display:none!important}')
        (OUT/f'{site}.html').write_text(page.content(),encoding='utf-8')
        for width,name in [(390,'mobile'),(1440,'desktop')]:
            page.set_viewport_size({'width':width,'height':1000})
            page.wait_for_timeout(500)
            if site=='resilia':
                page.add_style_tag(content='iframe,[role="dialog"],[class*="popup"],[id*="popup"],[class*="modal"],[id*="modal"]{display:none!important}')
                page.evaluate('''()=>{for(const e of document.querySelectorAll('body *')){if(getComputedStyle(e).position==='fixed'&&/scratch|in luck/i.test(e.textContent||''))e.style.setProperty('display','none','important')}}''')
            selectors=['[data-v7-offers]','#usv6','offer-block','.purchase-options']
            found=None
            for selector in selectors:
                loc=page.locator(selector)
                if loc.count() and loc.first.is_visible():found=loc.first;break
            if not found:
                found=page.get_by_text('Buy One',exact=True).first if site=='resilia' else page.get_by_text('Buy 1, Get 1 FREE',exact=False).first
            if found.count():found.evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-150)')
            page.wait_for_timeout(400)
            if site=='resilia':page.evaluate('''()=>{for(const e of document.querySelectorAll('body *')){if(getComputedStyle(e).position==='fixed'&&/scratch|in luck/i.test(e.textContent||''))e.style.setProperty('display','none','important')}}''')
            page.screenshot(path=str(OUT/f'{site}-{name}-before.png'))
            if found.count() and found.is_visible():found.screenshot(path=str(OUT/f'{site}-{name}-section.png'))
            report=page.evaluate('''() => {
              const rows=[];
              for(const e of document.querySelectorAll('body *')){
                if(!e.getClientRects().length||e.children.length>5)continue;
                const s=getComputedStyle(e),t=(e.innerText||'').trim();
                const green=c=>{const n=c.match(/[\\d.]+/g);return n&&n.length>=3&&+n[1]>+n[0]*1.2&&+n[1]>+n[2]*.9&&+n[0]<120};
                if(green(s.color)||green(s.backgroundColor)||green(s.borderTopColor)) rows.push({tag:e.tagName,cls:e.className,id:e.id,text:t.slice(0,75),color:s.color,bg:s.backgroundColor,border:s.borderTopColor,font:s.fontFamily,size:s.fontSize,line:s.lineHeight,padding:s.padding,gap:s.gap});
              }return rows.slice(0,200);
            }''')
            (OUT/f'{site}-{name}-styles.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(site,'captured',flush=True)
        context.close()
    browser.close()
