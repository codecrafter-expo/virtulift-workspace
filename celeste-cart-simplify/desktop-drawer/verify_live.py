"""
Verify the desktop drawer on whatever theme is currently LIVE. Reads only.

Run it straight after publish_to_live.py --write. Every measurement asserts
Shopify.theme.role === 'main' in the same call, so a stray ?preview_theme_id=
cookie cannot hand back a pass for the wrong theme (that has happened before -
see round 16 in ../README.md).

All traffic is tagged CelesteQAbot by celeste_qa_ua, so none of it lands in the
store's session or conversion numbers.

  python verify_live.py
"""
import celeste_qa_ua  # noqa: F401  -- tags every store request as CelesteQAbot
import json, sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LEG = 45111677354035    # UltraSculpt v3-0, Black / 7/8 / S
TANK = 44385962065971   # UltraSculpt Twist Tank
HALARA = 44936958115891
SB1 = {"_sb_pair": "1", "_sb_offer": "b1g1f", "_sb_set": "qalive01",
       "_sb_name": "UltraSculpt High-Waisted Tummy Control Leggings",
       "_sb_ship": "Free shipping", "_sb_eta": "October 28"}
SB2 = dict(SB1, **{"_sb_pair": "2", "_sb_free": "1"})
ADDON = {"_sb_addon": "1", "_sb_cmp": "2395"}

ADD = """([v, props]) => fetch('/cart/add.js', {method:'POST',
  headers:{'Content-Type':'application/json'},
  body: JSON.stringify({items:[{id:v, quantity:1, properties:props}]})}).then(r => r.status)"""

GEO = """() => {
  if (!window.Shopify || Shopify.theme.role !== 'main') throw new Error('NOT LIVE: ' + JSON.stringify(window.Shopify && Shopify.theme));
  const box = s => { const el = document.querySelector(s); if(!el) return null;
    const r = el.getBoundingClientRect();
    return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  const cs = (s,p) => { const el = document.querySelector(s); return el ? getComputedStyle(el)[p] : null; };
  const hdr = box('.hl-hdr'), pan = box('#MainContent');
  return { theme: Shopify.theme.id, role: Shopify.theme.role, w: innerWidth,
    hlBag: !!document.querySelector('hl-bag'), sb: !!document.querySelector('.sb-cart'),
    hdr, panel: pan, seam: (hdr && pan) ? pan[1] - (hdr[1] + hdr[3]) : null,
    panelPos: cs('#MainContent','position'),
    sbPanel: box('.sb-cart__panel'), sbPanelPos: cs('.sb-cart__panel','position'),
    foot: box('.hl-foot'), cyfItem: box('.hl-cyf__item'),
    lines: document.querySelectorAll('.sb-line').length,
    docScroll: document.documentElement.scrollHeight - innerHeight };
}"""

fails = []


def check(label, cond, detail=""):
    print("  %-46s %s  %s" % (label, "OK" if cond else "*** FAIL ***", detail))
    if not cond:
        fails.append(label)


with sync_playwright() as p:
    b = p.chromium.launch(headless=True)

    print("\n=== Halara bag (/cart?view=halara) ===")
    for w, h in [(1440, 900), (1024, 800), (768, 900), (390, 844)]:
        ctx = b.new_context(viewport={"width": w, "height": h})
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:90]))
        pg.goto("https://celestelamour.com/cart/clear", wait_until="domcontentloaded", timeout=60000)
        pg.evaluate(ADD, [HALARA, {}])
        pg.goto("https://celestelamour.com/cart?view=halara&no_popup=1", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_selector(".hl-bag", timeout=30000)
        pg.wait_for_timeout(4000)
        d = pg.evaluate(GEO)
        if w >= 768:
            check("%dpx drawer 440 wide, pinned right" % w,
                  d["panel"] and d["panel"][2] == 440 and d["panel"][0] == w - 440 and d["panelPos"] == "fixed",
                  str(d["panel"]))
            check("%dpx header seam 0" % w, d["seam"] == 0, str(d["seam"]))
            check("%dpx Complete Your Fit card 198 wide" % w,
                  d["cyfItem"] and d["cyfItem"][2] == 198, str(d["cyfItem"]))
            check("%dpx no page scroll" % w, d["docScroll"] == 0, str(d["docScroll"]))
        else:
            check("%dpx phone layout untouched" % w, d["panelPos"] == "static", d["panelPos"])
        check("%dpx no JS errors" % w, not errs, str(errs[:2]))
        ctx.close()

    print("\n=== Simple BOGO bag (/cart) ===")
    for w, h in [(1440, 900), (768, 900), (390, 844)]:
        ctx = b.new_context(viewport={"width": w, "height": h})
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:90]))
        pg.goto("https://celestelamour.com/cart/clear", wait_until="domcontentloaded", timeout=60000)
        pg.evaluate(ADD, [LEG, SB1]); pg.evaluate(ADD, [LEG, SB2])
        pg.goto("https://celestelamour.com/cart?no_popup=1", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_selector(".sb-cart", timeout=30000)
        pg.wait_for_timeout(4000)
        d = pg.evaluate(GEO)
        if w >= 768:
            check("%dpx sb drawer 440 wide, pinned right" % w,
                  d["sbPanel"] and d["sbPanel"][2] == 440 and d["sbPanel"][0] == w - 440,
                  str(d["sbPanel"]))
        else:
            check("%dpx sb phone layout untouched" % w, d["sbPanelPos"] == "static", d["sbPanelPos"])
        check("%dpx sb renders 2 lines" % w, d["lines"] == 2, str(d["lines"]))
        check("%dpx no JS errors" % w, not errs, str(errs[:2]))
        ctx.close()

    print("\n=== which bag renders (the _sb_addon condition) ===")
    cases = [("addon line only", [(TANK, ADDON)], "sb"),
             ("two _sb_set lines", [(LEG, SB1), (LEG, SB2)], "sb"),
             ("no sb properties", [(TANK, {})], "hl"),
             ("_sb_set + addon", [(LEG, SB1), (LEG, SB2), (TANK, ADDON)], "sb")]
    for label, items, expect in cases:
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.goto("https://celestelamour.com/cart/clear", wait_until="domcontentloaded", timeout=60000)
        for v, props in items:
            pg.evaluate(ADD, [v, props])
        pg.goto("https://celestelamour.com/cart?no_popup=1", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(4500)
        d = pg.evaluate(GEO)
        got = "sb" if d["sb"] else ("hl" if d["hlBag"] else "NEITHER")
        check("%-22s -> %s" % (label, expect), got == expect, "got " + got)
        ctx.close()

    print("\n=== every page type still renders (theme.liquid) ===")
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.goto("https://celestelamour.com/cart/clear", wait_until="domcontentloaded", timeout=60000)
    for name, path, want in [("home", "/", 200), ("collection", "/collections/bestsellers", 200),
                             ("PDP", "/products/ultrasculpt-everyday-legging-b2g1f-49-95", 200),
                             ("v3-0 PDP", "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0", 200),
                             ("search", "/search?q=legging", 200),
                             ("policy", "/policies/refund-policy", 200),
                             ("empty cart", "/cart", 200)]:
        sep = "&" if "?" in path else "?"
        r = pg.goto("https://celestelamour.com%s%sno_popup=1" % (path, sep),
                    wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(2500)
        d = pg.evaluate("""() => ({
            role: Shopify.theme.role,
            liquidErr: /Liquid error|Liquid syntax error/i.test(document.body.innerHTML.slice(0, 200000)),
            main: !!document.querySelector('#MainContent'),
            len: (document.body.innerText || '').length })""")
        check("%-12s http %d, no Liquid error" % (name, r.status),
              r.status == want and not d["liquidErr"] and d["main"] and d["len"] > 200 and d["role"] == "main",
              "len=%d" % d["len"])
    ctx.close()

    pg = b.new_context().new_page()
    pg.goto("https://celestelamour.com/cart/clear", wait_until="domcontentloaded", timeout=60000)
    b.close()

print("\n" + ("ALL CHECKS PASSED" if not fails else "FAILED: %d\n  - %s" % (len(fails), "\n  - ".join(fails))))
sys.exit(1 if fails else 0)
