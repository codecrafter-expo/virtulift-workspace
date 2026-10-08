import sys,math,re
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
TH='146156912691'; PCT=20
# a 3-unit legging cart (earns B2G1F, so discounts are in play) + a tank
CASES=[('44945499848755:3', '3 leggings - B2G1F discount applies'),
       ('44945499848755:2', '2 leggings - no free unit'),
       ('44385962098739:3', '3 tanks - newly added to B2G1F'),
       ('44945499848755:2,44385962098739:1', 'mixed 2 leggings + 1 tank')]
with sync_playwright() as p:
    b=p.chromium.launch()
    for perm,label in CASES:
        pg=b.new_context(viewport={'width':430,'height':940}).new_page()
        pg.goto('https://celestelamour.com/cart/%s?preview_theme_id=%s'%(perm,TH),wait_until='domcontentloaded')
        pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
        pg.wait_for_timeout(2500)
        tid=pg.evaluate("()=>Shopify.theme.id")
        cart=pg.evaluate("async()=>await (await fetch('/cart.js')).json()")
        total=cart['total_price']                       # cents, after all discounts
        expect=math.floor(total*PCT/100)                # same floor the checkout block does
        shown=pg.evaluate("""()=>{const e=[...document.querySelectorAll('.hl-sum__credit')];
           return e.length>1? e[1].textContent.trim() : (e[0]?e[0].textContent.trim():null);}""")
        lab=pg.evaluate("""()=>{const e=document.querySelector('.hl-sum__credit');return e?e.textContent.trim():null;}""")
        note=pg.evaluate("""()=>{const e=document.querySelector('.hl-sum__credit-note');return e?e.textContent.trim():null;}""")
        got=None
        if shown:
            m=re.search(r'([\d,]+\.?\d*)',shown)
            if m: got=round(float(m.group(1).replace(',',''))*100)
        ok = got==expect
        print('%-36s theme=%s' % (label,tid))
        print('   cart total $%.2f  expected credit $%.2f  shown %-9s %s'
              %(total/100, expect/100, shown, 'MATCH' if ok else 'MISMATCH'))
        for it in cart['items']:
            print('      %-28s qty%d  $%.2f'%(it['product_title'][:28],it['quantity'],it['line_price']/100))
        print('   label=%r' % lab)
        if note: print('   note =%r' % note)
        pg.close()
    b.close()
