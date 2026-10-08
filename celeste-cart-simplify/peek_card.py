import sys,re
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':430,'height':940}).new_page()
    pg.goto('https://celestelamour.com/cart/44733667377267:1',wait_until='domcontentloaded')
    pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
    pg.wait_for_selector('.hl-cyf__item',timeout=20000); pg.wait_for_timeout(2000)
    h=pg.eval_on_selector('.hl-cyf__item','e=>e.outerHTML')
    h=re.sub(r'\s+',' ',h)
    print(h[:1500])
    b.close()
