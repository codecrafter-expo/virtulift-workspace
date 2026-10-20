# -*- coding: utf-8 -*-
"""The browse row: is it under the thumbnails, does it move the gallery, does the free
pair follow it, and does it stop following once step 2 is used?"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
PAGES = [("V1", "ultrasculpt-high-waisted-tummy-control-leggings"),
         ("V2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
         ("V3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0")]

STATE = r"""() => {
  const q = s => document.querySelector(s);
  const top = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null;
  const tile = q('.pdp-media-item.is-visible');
  return {
    browseTop: top(q('[data-clx-browse-root]')),
    thumbsTop: top(q('.pdp-mobile-media-thumbs')),
    heroTop: top(q('.clx-sq-hero')),
    swatches: document.querySelectorAll('[data-clx-browse]').length,
    browseName: (q('[data-clx-browse-name]') || {}).textContent || null,
    onSwatch: (q('[data-clx-browse].is-on') || {}).getAttribute
      ? q('[data-clx-browse].is-on').getAttribute('data-clx-browse') : null,
    paid: (q('[data-clx-picked="paid"]') || {}).textContent || null,
    free: (q('[data-clx-picked="free"]') || {}).textContent || null,
    gallery: tile ? tile.getAttribute('data-media-alt') : null,
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for label, handle in PAGES:
            ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                       device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            await pg.add_init_script("window.__clxErrors=[];addEventListener('error',"
                                     "e=>__clxErrors.push(String(e.message)));")
            await pg.goto("https://celestelamour.com/products/%s?preview_theme_id=146535022643"
                          "&no_popup=1" % handle, wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector("[data-clx-browse-root]", timeout=45000)
            await pg.wait_for_timeout(4500)
            for sel in ("button:has-text('Decline')",):
                try:
                    b = pg.locator(sel).first
                    if await b.is_visible():
                        await b.click(timeout=4000); await pg.wait_for_timeout(900)
                except Exception:
                    pass

            print("\n=== %s" % label)
            d = await pg.evaluate(STATE)
            print("  under thumbs: browse=%s thumbs=%s hero=%s   swatches=%d"
                  % (d["browseTop"], d["thumbsTop"], d["heroTop"], d["swatches"]))
            print("  start        : %s" % json.dumps(
                {k: d[k] for k in ("browseName", "onSwatch", "paid", "free", "gallery")},
                ensure_ascii=False))

            await pg.locator('[data-clx-browse="Evening Red"]').click()
            await pg.wait_for_timeout(2200)
            d = await pg.evaluate(STATE)
            print("  browse->Red  : %s" % json.dumps(
                {k: d[k] for k in ("browseName", "paid", "free", "gallery")},
                ensure_ascii=False))

            await pg.locator('[data-clx-card="free"][data-clx-colour="Carbon"]').first.click()
            await pg.wait_for_timeout(1200)
            await pg.locator('[data-clx-browse="Grass Grey Green"]').click()
            await pg.wait_for_timeout(2200)
            d = await pg.evaluate(STATE)
            print("  free picked, then browse->Green: %s" % json.dumps(
                {k: d[k] for k in ("browseName", "paid", "free", "gallery")},
                ensure_ascii=False))
            print("  js errors    : %s" % await pg.evaluate("window.__clxErrors || []"))
            await pg.screenshot(path=os.path.join(SHOTS, "browse_%s.png" % label.lower()),
                                full_page=True)
            await ctx.close()
        await br.close()

asyncio.run(main())
