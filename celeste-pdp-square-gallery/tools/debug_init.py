# -*- coding: utf-8 -*-
"""Does init() reach the end? Catch any exception it throws."""
import sys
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
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:260]))
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4500)
        print("page errors:")
        for e in errs:
            print("  -", e)
        print("\nclxPair array exists:", await pg.evaluate("Array.isArray(window.__clxPair)"))
        # re-run the same selectors init() uses and report which one throws
        probe = r"""() => {
          const root = document.querySelector('[data-clx-pair]');
          const sid = root.getAttribute('data-section-id');
          const out = {sid: sid};
          try { out.closest = !!root.closest('[data-section-id="' + sid + '"].pp-section-' + sid); }
          catch (e) { out.closestErr = String(e); }
          try { out.fallback = !!document.querySelector('.pp-section-' + sid); }
          catch (e) { out.fallbackErr = String(e); }
          try { out.json = !!document.getElementById('ProductJson-' + sid); }
          catch (e) { out.jsonErr = String(e); }
          try { out.atc = !!document.getElementById('pdp-add-to-bag-' + sid); }
          catch (e) { out.atcErr = String(e); }
          return out;
        }"""
        print("selector probe:", json.dumps(await pg.evaluate(probe), indent=1))
        await br.close()

asyncio.run(main())
