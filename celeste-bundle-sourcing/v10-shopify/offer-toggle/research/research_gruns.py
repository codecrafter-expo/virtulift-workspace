"""Read-only live Gruns offer-selector research, no cart or checkout."""
from pathlib import Path
from urllib.parse import urlparse
import json
import re
from playwright.sync_api import sync_playwright

OUT=Path(__file__).resolve().parent
R={'url':'https://gruns.co/products/gruns','viewports':[],'blocked_writes':[]}
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True)
    context=browser.new_context(viewport={'width':393,'height':852},service_workers='block')
    def guard(route):
        q=route.request; path=urlparse(q.url).path
        if q.method not in {'GET','HEAD','OPTIONS'} and re.search(r'/(cart|checkout)(?:[/.]|$)',path):
            R['blocked_writes'].append(path);route.abort()
        else:route.continue_()
    context.route('**/*',guard)
    page=context.new_page()
    page.goto(R['url'],wait_until='domcontentloaded',timeout=90000)
    heading=page.get_by_text('How many Adults?',exact=True).first
    heading.wait_for(timeout=40000)
    page.wait_for_timeout(1800)
    for width,height in [(393,852),(1440,1000)]:
        page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(350)
        heading.evaluate('e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-160)')
        page.wait_for_timeout(350)
        data=heading.evaluate('''e=>{
          const rect=x=>{const r=x.getBoundingClientRect(),s=getComputedStyle(x);return{tag:x.tagName,cls:x.className,text:x.innerText,width:r.width,height:r.height,x:r.x,y:r.y,background:s.backgroundColor,color:s.color,font:s.fontFamily,fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,padding:s.padding,margin:s.margin,border:s.border,borderRadius:s.borderRadius,gap:s.gap,display:s.display,transition:s.transition}};
          return{width:innerWidth,heading:rect(e),ancestors:[e.parentElement,e.parentElement.parentElement,e.parentElement.parentElement.parentElement].map(x=>({rect:rect(x),html:x.outerHTML.slice(0,15000)}))};
        }''')
        field=page.locator('[data-quantity-fieldset]:visible')
        data['states']=[]
        for choice in ['1','2','1']:
            start=page.evaluate('({scroll:scrollY,url:location.href})')
            field.locator('label').filter(has_text=re.compile('^'+choice+'$')).click()
            page.wait_for_timeout(450)
            state=field.evaluate('''e=>{
              const r=x=>{const b=x.getBoundingClientRect(),s=getComputedStyle(x);return{text:x.innerText,width:b.width,height:b.height,x:b.x,y:b.y,font:s.fontFamily,fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,border:s.border,borderRadius:s.borderRadius,padding:s.padding,margin:s.margin,gap:s.gap,background:s.backgroundColor,color:s.color,transition:s.transition,boxShadow:s.boxShadow}};
              const wrap=e.closest('.usnacks-buybox--quantity-selector'),head=wrap.querySelector('.quantity-selector-info--heading');
              return{selected:e.querySelector('input:checked')?.value,pill:r(e),inner:r(e.querySelector('div')),segments:[...e.querySelectorAll('label')].map(r),header:r(head),badge:r(head.querySelector('.buybox-discount-tag')),scroll:scrollY,bodyPreview:wrap.parentElement.innerText.slice(0,1800)};
            }''')
            state['choice']=choice;state['scrollDelta']=state['scroll']-start['scroll']
            state['urlChanged']=page.url!=start['url']
            data['states'].append(state)
            page.screenshot(path=str(OUT/f'gruns-{width}-choice{choice}.png'))
            page.locator('.usnacks-buybox--quantity-selector').screenshot(path=str(OUT/f'gruns-{width}-pill{choice}.png'))
        R['viewports'].append(data)
    (OUT/'research.json').write_text(json.dumps(R,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(R,indent=2))
    context.close();browser.close()
