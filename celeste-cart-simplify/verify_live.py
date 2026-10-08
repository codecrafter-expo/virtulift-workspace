import sys
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401  CelesteQAbot on every storefront request
from playwright.sync_api import sync_playwright
VAR='44733667377267'
EXP=[('Sculpt Twist Crop Tank','638196164318'),('Ruched Cool-Touch Tank','4038104440'),
     ('Everyday Padded Crop Tank','5640477519'),('Cool-Touch Ruched Crew Top','126555466216'),
     ('Washed Wide-Leg Jean','1802423442'),('Atelier High-Rise Flare Pant','070330590238')]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2)
    pg=ctx.new_page()
    pg.goto('https://celestelamour.com/cart/%s:1'%VAR,wait_until='domcontentloaded')
    pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
    info=pg.evaluate("()=>({id:Shopify.theme.id,role:Shopify.theme.role,name:Shopify.theme.name})")
    print('theme:',info)
    assert info['role']=='main', 'NOT THE LIVE THEME - preview pin active'
    pg.add_style_tag(content="dialog,.shopify-pc__banner,#shopify-pc__banner,[class*='consent'],[id*='consent']{display:none!important}")
    pg.wait_for_selector('.hl-cyf__item img',timeout=20000); pg.wait_for_timeout(2500)
    cards=pg.eval_on_selector_all('.hl-cyf__item',
      "els=>els.map(e=>({t:(e.querySelector('.hl-cyf__title')||{}).textContent||'',"
      "lab:(e.querySelector('.hl-cyf__price-discount')||{}).textContent||'',"
      "img:(e.querySelector('img')||{}).src||''}))")
    print('cards:',len(cards)); ok=True
    for (t,f),c in zip(EXP,cards+[{}]*9):
        imgok = f in (c.get('img') or ''); titok = t[:14] in (c.get('t') or '')
        lab=(c.get('lab') or '').strip()
        good = imgok and titok and 'Get 1 Free' in lab
        ok &= good
        print('  %-30s img=%-5s title=%-5s label=%-22r %s'%(t[:30],imgok,titok,lab[:22],'OK' if good else 'CHECK'))
    el=pg.query_selector('.hl-cyf, [data-hl-recs]')
    (el or pg).screenshot(path='live_rail.png')
    print('\nLIVE RAIL CORRECT' if ok else '\nSOMETHING OFF')
    b.close()
