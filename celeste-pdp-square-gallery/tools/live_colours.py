# -*- coding: utf-8 -*-
"""What colours and what image shapes does the LIVE everyday legging page actually show?"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?no_popup=1"

JS = r"""() => {
  const qa = s => Array.from(document.querySelectorAll(s));
  const sw = qa('[data-swatch],[data-shop-look-color],.sb-swatch,[class*=swatch] button,button[class*=swatch],[class*=swatch][role=radio]')
    .map(b => (b.getAttribute('data-swatch') || b.getAttribute('aria-label') ||
               b.getAttribute('title') || b.textContent || '').trim())
    .filter(Boolean);
  const imgs = qa('img').filter(i => /cdn\.shopify|halaracdn/.test(i.currentSrc || i.src))
    .map(i => ({w: i.naturalWidth, h: i.naturalHeight,
                r: i.naturalHeight ? +(i.naturalWidth / i.naturalHeight).toFixed(3) : null,
                box: Math.round(i.getBoundingClientRect().width) + 'x' +
                     Math.round(i.getBoundingClientRect().height),
                src: (i.currentSrc || i.src).split('/').pop().split('?')[0].slice(0, 46)}))
    .filter(i => i.w > 200);
  return {
    theme: window.Shopify && Shopify.theme ? Shopify.theme.id : null,
    swatchLabels: Array.from(new Set(sw)),
    swatchCount: sw.length,
    optionLabels: qa('select option').map(o => o.textContent.trim()).slice(0, 40),
    images: imgs.slice(0, 40),
    squareImages: imgs.filter(i => i.r === 1).length,
    totalImages: imgs.length,
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(6000)
        for sel in ("button:has-text('Decline')", "button:has-text('Reject')"):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(1000); break
            except Exception:
                pass
        await pg.evaluate("window.scrollTo(0, 1200)")
        await pg.wait_for_timeout(2500)
        print(json.dumps(await pg.evaluate(JS), indent=1, ensure_ascii=False))
        await br.close()

asyncio.run(main())
