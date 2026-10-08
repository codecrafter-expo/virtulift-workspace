import sys
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2).new_page()
    pg.goto('https://celestelamour.com/cart/44945499848755:2,44385962098739:1?preview_theme_id=146156912691',
            wait_until='domcontentloaded')
    pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
    pg.wait_for_timeout(3000)
    pg.add_style_tag(content="dialog,.shopify-pc__banner,#shopify-pc__banner,[class*='consent'],[id*='consent']{display:none!important}")
    el=pg.query_selector('.hl-sum__table')
    if el:
        box=el.bounding_box()
        el.scroll_into_view_if_needed(); pg.wait_for_timeout(800)
        box=el.bounding_box()
        pg.screenshot(path='celeste_credit.png',
            clip={'x':0,'y':max(0,box['y']-14),'width':430,'height':min(400,box['height']+210)})
        print('saved celeste_credit.png')
    print('theme',pg.evaluate("()=>Shopify.theme.id"))
    b.close()
