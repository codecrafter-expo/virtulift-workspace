# -*- coding: utf-8 -*-
"""The button must quote what the bag charges, whichever delivery option is chosen, and
the express note must appear only for Express."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "-v3-0?preview_theme_id=146535022643&no_popup=1")

STATE = ("() => {"
         " var chip = document.querySelector('.clx-atc-price');"
         " var note = document.querySelector('.clx-ship__note');"
         " var eta = document.querySelector('.clx-ship__eta');"
         " var on = document.querySelector('.clx-ship__opt.is-on');"
         " return {chosen: on ? on.getAttribute('data-clx-ship-opt') : null,"
         "         button: chip ? chip.textContent.trim() : null,"
         "         note: note && !note.hidden ? note.textContent.trim() : null,"
         "         eta: eta ? eta.textContent.split(String.fromCharCode(10)).join(' ').trim()"
         "              : null}; }")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector(".clx-ship", timeout=45000)
        await pg.wait_for_timeout(5500)
        print("free   :", json.dumps(await pg.evaluate(STATE), ensure_ascii=False))
        await pg.evaluate("() => document.querySelector('[data-clx-ship-opt=\"express\"]').click()")
        await pg.wait_for_timeout(1300)
        print("express:", json.dumps(await pg.evaluate(STATE), ensure_ascii=False))
        await pg.evaluate("() => document.querySelector('[data-clx-ship-opt=\"free\"]').click()")
        await pg.wait_for_timeout(1300)
        print("back   :", json.dumps(await pg.evaluate(STATE), ensure_ascii=False))

        # and what the bag actually charges, so the button can be checked against it
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await pg.evaluate("() => document.querySelector('[data-clx-ship-opt=\"express\"]').click()")
        await pg.wait_for_timeout(800)
        await pg.evaluate("() => document.querySelector('.pdp-size-option-block .pdp-size-btn').click()")
        await pg.wait_for_timeout(1200)
        try:
            await pg.evaluate("() => document.querySelector('[data-clx-atc]').click()")
        except Exception:
            pass
        await pg.wait_for_timeout(6000)
        cart = await pg.evaluate('async () => (await fetch("/cart.js")).json()')
        print("\nbag after adding with Express chosen: $%.2f across %d lines"
              % (cart["total_price"] / 100.0, len(cart["items"])))
        print("cart attributes:", json.dumps(cart.get("attributes") or {}, ensure_ascii=False))
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()

asyncio.run(main())
