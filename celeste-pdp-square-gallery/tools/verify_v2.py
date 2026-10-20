# -*- coding: utf-8 -*-
"""Compare V1 (photo cards) and V2 (colour dots): same page, one difference."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
THEME = 146535022643
PAGES = [
    ("V1 cards", "ultrasculpt-high-waisted-tummy-control-leggings", "v1"),
    ("V2 dots", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0", "v2"),
]

PROBE = r"""() => {
  const q = s => document.querySelector(s), qa = s => Array.from(document.querySelectorAll(s));
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect();
    const c = getComputedStyle(el);
    return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const top = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null;
  const tile = q('.pdp-media-item.is-visible');
  return {
    style: (q('[data-clx-pair]') || {}).className || null,
    annc: vis(q('.clx-annc')),
    headline: (q('.clx-sq-title') || {}).textContent
      ? q('.clx-sq-title').textContent.replace(/\s+/g, ' ').trim() : null,
    cards: qa('.clx-pair__card').length, dots: qa('.clx-dot').length,
    paidControls: qa('[data-clx-card="paid"]').length,
    freeControls: qa('[data-clx-card="free"]').length,
    pickerTop: top(q('[data-clx-pair]')),
    pickerHeight: q('[data-clx-pair]')
      ? Math.round(q('[data-clx-pair]').getBoundingClientRect().height) : null,
    lengthTop: top(q('.pdp-length-option-block')), sizeTop: top(q('.pdp-size-option-block')),
    atcType: q('[data-clx-atc]') ? q('[data-clx-atc]').getAttribute('type') : null,
    cartDrawer: !!q('[data-sb-cart], .sb-cart, #sb-cart'),
    tile: tile ? {w: Math.round(tile.getBoundingClientRect().width),
                  h: Math.round(tile.getBoundingClientRect().height),
                  alt: tile.getAttribute('data-media-alt')} : null,
    docHeight: Math.round(document.documentElement.scrollHeight),
    errors: window.__clxErrors || [],
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for label, handle, tag in PAGES:
            ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                       device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            await pg.add_init_script("window.__clxErrors=[];addEventListener('error',"
                                     "e=>__clxErrors.push(String(e.message)));")
            url = ("https://celestelamour.com/products/%s?preview_theme_id=%d&no_popup=1"
                   % (handle, THEME))
            await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
            await pg.wait_for_timeout(4000)
            for sel in ("button:has-text('Decline')",):
                try:
                    b = pg.locator(sel).first
                    if await b.is_visible():
                        await b.click(timeout=4000); await pg.wait_for_timeout(1000)
                except Exception:
                    pass
            print("\n=== %s" % label)
            print(json.dumps(await pg.evaluate(PROBE), indent=1, ensure_ascii=False))
            await pg.screenshot(path=os.path.join(SHOTS, "%s_full.png" % tag), full_page=True)
            await ctx.close()
        await br.close()

asyncio.run(main())
