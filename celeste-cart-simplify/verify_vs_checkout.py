import sys,math,re
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
PERM='44945499848755:2,44385962098739:1'; PCT=20
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':430,'height':940}); pg=ctx.new_page()
    pg.goto('https://celestelamour.com/cart/%s?preview_theme_id=146156912691'%PERM,wait_until='domcontentloaded')
    pg.goto('https://celestelamour.com/cart?view=halara&no_popup=1',wait_until='domcontentloaded')
    pg.wait_for_timeout(2500)
    cart=pg.evaluate("async()=>await (await fetch('/cart.js')).json()")
    cart_shown=pg.evaluate("""()=>{const e=[...document.querySelectorAll('.hl-sum__credit')];return e[1]?e[1].textContent.trim():null;}""")
    print('CART   total $%.2f   credit line %s'%(cart['total_price']/100, cart_shown))
    print('       floor(total*%d/100) = $%.2f'%(PCT, math.floor(cart['total_price']*PCT/100)/100))
    pg.goto('https://celestelamour.com/checkout',wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(9000)
    txt=pg.evaluate("()=>document.body.innerText")
    m=re.search(r'earn up to\s*\$?([\d,]+\.\d{2})\s*in store credit',txt,re.I)
    print('\nCHECKOUT banner:', m.group(0) if m else 'NOT FOUND')
    if not m:
        for line in txt.split('\n'):
            if 'credit' in line.lower(): print('   credit line:',line.strip()[:110])
    else:
        ck=round(float(m.group(1).replace(',',''))*100)
        cl=round(float(re.search(r'([\d,]+\.\d{2})',cart_shown).group(1).replace(',',''))*100)
        print('\ncart $%.2f  vs  checkout $%.2f   %s'%(cl/100,ck/100,'MATCH' if cl==ck else 'MISMATCH'))
    pg.screenshot(path='checkout_credit.png')
    b.close()
