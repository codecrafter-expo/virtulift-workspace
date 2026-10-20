# -*- coding: utf-8 -*-
"""Three checks: no raw bag drawer on the product page, an orphan free pair cannot cost
nothing, and Keep shopping returns to the product just left.

The orphan cart is built on purpose here - that is the state that produced a $0.00
checkout on 2026-10-20 - and cleared again at the end.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
URL = ("https://celestelamour.com/products/%s?preview_theme_id=146535022643&no_popup=1"
       % HANDLE)

PDP_PROBE = ("() => ({sbCartInDom: !!document.querySelector('.sb-cart, [data-sb-cart]'),"
             " remembered: sessionStorage.getItem('clxLastProduct')})")

BAG_PROBE = ("() => {"
             " var t = document.body.innerText.split(String.fromCharCode(10)).join(' ');"
             " var i = t.indexOf('Total');"
             " var back = document.querySelector('.sb-cart__back');"
             " var co = document.querySelector('.sb-cart__go, [data-sb-go]');"
             " return {totalArea: i > -1 ? t.slice(i, i + 30) : null,"
             "         checkout: co ? co.textContent.trim() : null,"
             "         backHref: back ? back.getAttribute('href') : null}; }")

ORPHAN = ("async (id) => { await fetch('/cart/add.js', {method:'POST',"
          " headers:{'Content-Type':'application/json'}, body: JSON.stringify({items:["
          " {id:id, quantity:1, properties:{_sb_pair:'2', _sb_free:'1',"
          "  _sb_set:'orphantest', _sb_offer:'b1g1f'}}]})}); }")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(5000)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        print("on the product page:", json.dumps(await pg.evaluate(PDP_PROBE),
                                                 ensure_ascii=False))

        vid = await pg.evaluate(
            "() => { const sid = document.querySelector('[data-clx-pair]')"
            ".getAttribute('data-section-id');"
            " return JSON.parse(document.getElementById('ProductJson-' + sid).textContent)"
            ".find(v => v.available).id; }")
        try:
            await pg.evaluate(ORPHAN, vid)
        except Exception:
            pass
        await pg.wait_for_timeout(5000)

        await pg.goto("https://celestelamour.com/cart?preview_theme_id=146535022643",
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5500)
        print("orphan free pair in the bag:",
              json.dumps(await pg.evaluate(BAG_PROBE), ensure_ascii=False))
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()


asyncio.run(main())
