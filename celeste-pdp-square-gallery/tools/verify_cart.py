# -*- coding: utf-8 -*-
"""Add to bag from the preview and read back what landed in the cart.

Clears the cart before and after, so it leaves nothing behind. CelesteQAbot on every request.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")


async def run(label, paid, free):
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4000)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await pg.evaluate("sessionStorage.removeItem('clxPairLog')")
        await pg.locator('[data-clx-card="paid"][data-clx-colour="%s"]' % paid).click()
        await pg.wait_for_timeout(1800)
        await pg.locator('[data-clx-card="free"][data-clx-colour="%s"]' % free).click()
        await pg.wait_for_timeout(700)
        await pg.locator(".pdp-size-option-block .pdp-size-btn").nth(1).click()
        await pg.wait_for_timeout(1500)
        sid = await pg.evaluate(
            "document.querySelector('[data-clx-pair]').getAttribute('data-section-id')")
        try:
            await pg.locator("#pdp-add-to-bag-" + sid).click(timeout=9000)
        except Exception as e:
            print("  click err:", str(e)[:90])
        await pg.wait_for_timeout(7000)
        print("== %s   (paid %s / free %s)" % (label, paid, free))
        print("   log  :", await pg.evaluate("sessionStorage.getItem('clxPairLog')"))
        cart = await pg.evaluate('async () => (await fetch("/cart.js")).json()')
        print("   lines:", len(cart["items"]))
        for i in cart["items"]:
            pr = i.get("properties") or {}
            print("    - %-28s qty=%s  pair=%s free=%s"
                  % (i.get("variant_title") or i["title"][:28], i["quantity"],
                     pr.get("_sb_pair"), pr.get("_sb_free")))
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()


asyncio.run(run("two different colours", "Evening Red", "Carbon"))
asyncio.run(run("same colour for both", "Carbon", "Carbon"))
