"""Local visual check of the actual gallery CSS with opaque output files."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
css=(ROOT/'theme-after/assets/sb-pdp.css').read_text(encoding='utf-8')
types=['hero','slimming-look','shape-support','no-roll-no-slip']
slides=''.join('<div class="sb-gal__slide"><picture><source media="(max-width:989px)" srcset="'+(ROOT/'opaque-final'/('mobile-black-'+t+'.png')).as_uri()+'"><img src="'+(ROOT/'opaque-final'/('desktop-black-'+t+'.png')).as_uri()+'"></picture></div>' for t in types)
html='<meta name="viewport" content="width=device-width,initial-scale=1"><style>'+css+'body{margin:0}.sb-gal{max-width:664px}.sb-page{font-family:Arial}</style><div class="sb-page"><div class="sb-main"><div class="sb-gal"><div class="sb-gal__stage"><div class="sb-gal__stamp"><i>BUY 1</i><b>GET 1</b><b>FREE</b></div><div class="sb-gal__track">'+slides+'</div><div class="sb-gal__dots"><button class="sb-gal__dot is-on"></button><button class="sb-gal__dot"></button><button class="sb-gal__dot"></button><button class="sb-gal__dot"></button></div></div></div></div></div>'
path=ROOT/'qa/local-frame.html'
path.write_text(html,encoding='utf-8')
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page()
    for mode,width,height in [('mobile',390,844),('desktop',1440,1050)]:
        page.set_viewport_size({'width':width,'height':height})
        page.goto(path.as_uri())
        page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
        for i in [0,1,3]:
            page.locator('.sb-gal__track').evaluate('(e,i)=>e.scrollLeft=e.children[i].offsetLeft',i)
            page.wait_for_timeout(200)
            page.locator('.sb-gal').screenshot(path=str(ROOT/'qa'/f'local-{mode}-{i}.png'))
        assert page.locator('.sb-gal__stamp').evaluate('e=>e.getBoundingClientRect().bottom<=document.querySelector(".sb-gal__track").getBoundingClientRect().top')
    browser.close()
print('PASS local stamp has no overlap with photo track.')
