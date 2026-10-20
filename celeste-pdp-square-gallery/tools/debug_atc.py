# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        logs = []
        pg.on("console", lambda m: logs.append("%s: %s" % (m.type, m.text[:160])))
        pg.on("pageerror", lambda e: logs.append("pageerror: %s" % str(e)[:200]))
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4500)
        print("script in dom:", await pg.evaluate("!!document.querySelector('script[data-clx-pair-js]')"))
        print("ready flag   :", await pg.evaluate("document.querySelector('[data-clx-pair]').getAttribute('data-clx-ready')"))

        await pg.locator('[data-clx-card="paid"][data-clx-colour="Evening Red"]').click()
        await pg.wait_for_timeout(1800)
        await pg.locator('[data-clx-card="free"][data-clx-colour="Carbon"]').click()
        await pg.wait_for_timeout(600)
        await pg.locator('.pdp-size-option-block .pdp-size-btn').nth(1).click()
        await pg.wait_for_timeout(1500)
        print("active       :", await pg.evaluate(
            "Array.from(document.querySelectorAll('.pdp-option-selector.active'))"
            ".map(e=>[e.getAttribute('data-option-position'),e.getAttribute('data-option-value')])"))
        print("picked       :", await pg.evaluate(
            "[document.querySelector('[data-clx-picked=\"paid\"]').textContent,"
            " document.querySelector('[data-clx-picked=\"free\"]').textContent]"))
        await pg.evaluate("window.__net=[];"
                          "const of_=window.fetch;window.fetch=function(u,o){"
                          "window.__net.push(String(u));return of_.apply(this,arguments);}")
        sid = await pg.evaluate("document.querySelector('[data-clx-pair]').getAttribute('data-section-id')")
        await pg.locator("#pdp-add-to-bag-" + sid).click()
        await pg.wait_for_timeout(5000)
        print("fetches      :", await pg.evaluate("window.__net || []"))
        print("decision log :", await pg.evaluate("window.__clxPair || []"))
        cart = await pg.evaluate("async () => (await fetch('/cart.js')).json()")
        print("cart lines   :", len(cart["items"]))
        for it in cart["items"]:
            print("   ", it["title"][:48], it["quantity"], it.get("properties"))
        await pg.evaluate("async () => { await fetch('/cart/clear.js', {method:'POST'}); }")
        print("console      :")
        for l in logs[-18:]:
            print("   ", l)
        await br.close()

asyncio.run(main())
