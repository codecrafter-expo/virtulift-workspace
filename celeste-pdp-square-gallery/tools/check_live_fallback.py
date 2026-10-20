# -*- coding: utf-8 -*-
"""What does the PUBLISHED theme do with this product? It has no product.square-hero.json.

Must run in a context that has never seen ?preview_theme_id=, because that cookie pins the
session to the preview theme (see the shopify-theme-preview-cookie-trap note).
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?no_popup=1")

JS = r"""() => ({
  theme: window.Shopify && Shopify.theme ? {id: Shopify.theme.id, role: Shopify.theme.role} : null,
  title: (document.querySelector('h1') || {}).textContent || null,
  hasSquareSection: !!document.querySelector('.clx-sqp'),
  hasHero: !!document.querySelector('.clx-sq-hero'),
  hasHalaraPdp: !!document.querySelector('.shopdev-halara-legging-product-page-new'),
  atc: Array.from(document.querySelectorAll('button,[role=button]'))
          .map(b => (b.textContent || '').replace(/\s+/g,' ').trim())
          .filter(t => /add to (bag|cart)/i.test(t)).slice(0, 3),
  price: (document.querySelector('.price, .pdp-price-display, [class*=price]') || {}).textContent
           ? document.querySelector('.price, .pdp-price-display, [class*=price]')
               .textContent.replace(/\s+/g,' ').trim().slice(0, 60) : null,
  bodyClass: document.body.className.slice(0, 120),
  h1Count: document.querySelectorAll('h1').length,
})"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        r = await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        print("HTTP %s" % r.status)
        await pg.wait_for_timeout(5000)
        for sel in ("button:has-text('Decline')", "button:has-text('Reject')"):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(1000); break
            except Exception:
                pass
        print(json.dumps(await pg.evaluate(JS), indent=1, ensure_ascii=False))
        os.makedirs(SHOTS, exist_ok=True)
        await pg.screenshot(path=os.path.join(SHOTS, "dup_on_published_theme.png"))
        await br.close()

asyncio.run(main())
