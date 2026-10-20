# -*- coding: utf-8 -*-
"""V3's Alo card: swipeable photos per colour, swatches, and the two sticky bars."""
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
  const strip = q('[data-clx-strip="paid"]');
  const annc = q('.clx-annc');
  const sticky = q('.pp-sticky-atc');
  return {
    pickerTop: top(q('[data-clx-pair]')),
    titleTop: top(q('.clx-sq-title')),
    lengthTop: top(q('.pdp-length-option-block')),
    style: (q('[data-clx-pair]') || {}).className || null,
    strips: qa('[data-clx-strip]').length,
    shotsPaid: strip ? strip.children.length : 0,
    stripScrollable: strip ? strip.scrollWidth > strip.clientWidth + 4 : null,
    dots: qa('[data-clx-stripdots="paid"] .clx-alo__dot').length,
    swatches: qa('.clx-alo__sw').length,
    paid: (q('[data-clx-picked="paid"]') || {}).textContent || null,
    free: (q('[data-clx-picked="free"]') || {}).textContent || null,
    anncPosition: annc ? getComputedStyle(annc).position : null,
    anncTop: annc ? getComputedStyle(annc).top : null,
    stickyAtc: sticky ? {present: true, position: getComputedStyle(sticky).position,
                         display: getComputedStyle(sticky).display} : {present: false},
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
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(5000)
        for sel in ("button:has-text('Decline')",):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(900)
            except Exception:
                pass
        print(json.dumps(await pg.evaluate(PROBE), indent=1, ensure_ascii=False))

        # swipe the paid card's photographs
        before = await pg.evaluate(
            "() => document.querySelector('[data-clx-strip=\"paid\"]').scrollLeft")
        await pg.evaluate("""() => { const s = document.querySelector('[data-clx-strip="paid"]');
          s.scrollTo({left: s.clientWidth, behavior: 'instant'}); s.dispatchEvent(new Event('scroll')); }""")
        await pg.wait_for_timeout(900)
        after = await pg.evaluate("""() => ({x: document.querySelector('[data-clx-strip="paid"]').scrollLeft,
          dot: Array.from(document.querySelectorAll('[data-clx-stripdots="paid"] .clx-alo__dot'))
                 .findIndex(d => d.classList.contains('is-on'))})""")
        print("\nswipe paid strip: %s -> %s" % (before, after))

        # a free swatch must not move the paid one, and vice versa
        await pg.locator('.clx-pair__step--free .clx-alo__sw').nth(3).click()
        await pg.wait_for_timeout(1500)
        await pg.locator('[data-clx-browse="Evening Red"]').click()
        await pg.wait_for_timeout(2000)
        print("after free pick then browse->Evening Red: %s" % await pg.evaluate(
            "() => ({paid: document.querySelector('[data-clx-picked=\"paid\"]').textContent,"
            " free: document.querySelector('[data-clx-picked=\"free\"]').textContent,"
            " gallery: document.querySelector('.pdp-media-item.is-visible')"
            ".getAttribute('data-media-alt')})"))

        await pg.evaluate("window.scrollTo(0, 1600)")
        await pg.wait_for_timeout(1500)
        print("scrolled: %s" % await pg.evaluate(
            "() => { const a=document.querySelector('.clx-annc'), s=document.querySelector('.pp-sticky-atc');"
            " return {anncOnScreen: a ? Math.round(a.getBoundingClientRect().top) : null,"
            "  stickyVisible: s ? (s.getBoundingClientRect().height > 0) : false}; }"))
        print("js errors: %s" % await pg.evaluate("window.__clxErrors || []"))
        await pg.screenshot(path=os.path.join(SHOTS, "v3_alo.png"), full_page=True)
        await br.close()

asyncio.run(main())
