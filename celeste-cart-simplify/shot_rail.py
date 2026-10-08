import sys
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401  -- tags every Celeste request as CelesteQAbot
from playwright.sync_api import sync_playwright
TH='146156912691'
VAR='44733667377267'  # a black UltraSculpt legging variant, so the bag is not empty
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2)
    pg=ctx.new_page()
    pg.goto('https://celestelamour.com/cart/%s:1?preview_theme_id=%s'%(VAR,TH),wait_until='domcontentloaded')
    pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
    tid=pg.evaluate("()=>window.Shopify&&Shopify.theme&&Shopify.theme.id")
    print('theme rendered:',tid)
    # Hide the consent dialog for the screenshot. Deliberately NOT clicking Accept:
    # nothing here should record a consent decision on anyone's behalf.
    pg.add_style_tag(content="dialog,.shopify-pc__banner,#shopify-pc__banner,"
                             "[class*='consent'],[id*='consent']{display:none!important}")
    try: pg.wait_for_selector('.hl-cyf__item img',timeout=15000)
    except Exception as e: print('rail wait:',e)
    pg.wait_for_timeout(2500)
    el=pg.query_selector('.hl-cyf, [data-hl-recs], .hl-bag__recs')
    if el: el.scroll_into_view_if_needed(); pg.wait_for_timeout(1200); el.screenshot(path='rail_mobile.png')
    else: pg.screenshot(path='rail_mobile.png',full_page=True)
    n=pg.eval_on_selector_all('.hl-cyf__item',"e=>e.length")
    print('cards in DOM:',n)
    b.close()
print('saved rail_mobile.png')
