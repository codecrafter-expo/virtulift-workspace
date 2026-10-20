# -*- coding: utf-8 -*-
"""Click each swatch and confirm the square gallery follows the colour."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")
READ = """() => Array.from(document.querySelectorAll('.pdp-media-item.is-visible'))
  .map(t => { const i = t.querySelector('img');
    return {alt: (t.getAttribute('data-media-alt') || '').slice(0, 30),
            nat: i ? i.naturalWidth + 'x' + i.naturalHeight : null}; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector(".pdp-color-swatch-grid", timeout=45000)
        await pg.wait_for_timeout(3500)
        for sel in ("button:has-text('Decline')",):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(1000)
            except Exception:
                pass
        for colour in ["Carbon", "Evening Red", "Grass Grey Green", "Black"]:
            sw = pg.locator(".pdp-color-swatch-grid [aria-label='Select %s']" % colour).first
            await sw.scroll_into_view_if_needed()
            await sw.click()
            await pg.wait_for_timeout(2200)
            tiles = await pg.evaluate(READ)
            ok = all(t["alt"].startswith(colour) for t in tiles) and len(tiles) > 0
            sizes = sorted({t["nat"] for t in tiles})
            print("%-18s %s  tiles=%d  natural=%s" % (colour, "OK " if ok else "MISMATCH",
                                                      len(tiles), sizes))
            for t in tiles[:3]:
                print("      %s" % t["alt"])
            if colour == "Evening Red":
                await pg.screenshot(path=os.path.join(SHOTS, "colour_evening_red.png"))
        errs = await pg.evaluate("window.__clxErrors || []")
        print("js errors: %s" % errs)
        await br.close()

asyncio.run(main())
