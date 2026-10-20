# -*- coding: utf-8 -*-
"""V3: colour above the name, delivery choice, wallet row, instalments, live dates."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1")

PROBE = r"""() => {
  const q = s => document.querySelector(s), qa = s => Array.from(document.querySelectorAll(s));
  const top = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null;
  const txt = el => el ? el.textContent.replace(/\s+/g, ' ').trim() : null;
  const row = q('.clx-atcrow');
  return {
    thumbsTop: top(q('.pdp-mobile-media-thumbs')),
    pickerTop: top(q('[data-clx-pair]')),
    pickerPlace: (q('[data-clx-pair]') || {}).className || null,
    titleTop: top(q('.clx-sq-title')),
    starsTop: top(q('.clx-sq-stars-row')),
    colourAboveTitle: top(q('[data-clx-pair]')) < top(q('.clx-sq-title')),
    shipTop: top(q('.clx-ship')),
    shipOptions: qa('.clx-ship__opt').map(b => txt(b)),
    trust: qa('.clx-ship__trust li').map(li => txt(li)),
    etaLine: txt(q('.clx-ship__eta')),
    etaAboveAtc: top(q('.clx-ship__eta')) < top(q('.clx-atcrow')),
    atcRow: row ? {
      top: top(row), width: Math.round(row.getBoundingClientRect().width),
      children: Array.from(row.children).map(c => ({
        cls: c.className.slice(0, 40),
        w: Math.round(c.getBoundingClientRect().width)}))} : null,
    walletPresent: !!q('.clx-atcrow__wallet'),
    walletHasButton: !!q('.clx-atcrow__wallet shopify-accelerated-checkout, ' +
                         '.clx-atcrow__wallet .shopify-payment-button__button'),
    instalments: txt(q('.clx-instal')),
    instalBelowRow: q('.clx-instal') && row
      ? top(q('.clx-instal')) > top(row) : null,
    errors: window.__clxErrors || [],
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.add_init_script("window.__clxErrors=[];addEventListener('error',"
                                 "e=>__clxErrors.push(String(e.message)));")
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-ship]", timeout=45000)
        await pg.wait_for_timeout(4500)
        for sel in ("button:has-text('Decline')",):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(1000)
            except Exception:
                pass
        print(json.dumps(await pg.evaluate(PROBE), indent=1, ensure_ascii=False))

        await pg.locator('[data-clx-ship-opt="express"]').click()
        await pg.wait_for_timeout(900)
        print("\nafter choosing express:", await pg.evaluate(
            "() => ({eta: document.querySelector('.clx-ship__eta').textContent"
            ".replace(/\s+/g,' ').trim(),"
            " ship: window.__clxShipping})"))
        await pg.screenshot(path=os.path.join(SHOTS, "v3_full.png"), full_page=True)
        await br.close()

asyncio.run(main())
