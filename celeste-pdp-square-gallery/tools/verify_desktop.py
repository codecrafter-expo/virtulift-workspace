# -*- coding: utf-8 -*-
"""The two things that made the desktop page look broken, plus proof the phone is intact.

    python tools/verify_desktop.py

1. The promo bar tracks the header. It is fixed at `--clx-hdr`, and the theme slides the
   header up by 60px on scroll without changing its height - so measuring the height left
   the bar marooned 60px low with the page scrolling through the slot above it.
2. The desktop gallery shows every photograph of the chosen colour. The theme marks the
   first six `is-visible` and leaves the rest at display:none with no "show more", so five
   of Black's eleven were unreachable and the column ended ~1000px above the info panel.
3. The phone is unchanged: the hero still has height, and only one colour is on screen.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BASE = ("https://celestelamour.com/products/%s"
        "?preview_theme_id=146535022643&no_popup=1&cb=%d")
VERSIONS = [("V1", "ultrasculpt-high-waisted-tummy-control-leggings"),
            ("V2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
            ("V3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0")]
HIDE = ("#shopify-pc__banner,.shopify-pc__banner,"
        "#preview-bar-iframe{display:none !important}")

BAR = """() => {
  const h = document.querySelector('.hl-hdr').getBoundingClientRect();
  const b = document.querySelector('.clx-annc').getBoundingClientRect();
  return Math.round(b.top) - Math.round(h.bottom);
}"""

GALLERY = """() => {
  const panel = document.querySelector('.pdp-media-panel');
  const info  = document.querySelector('.pdp-info-panel');
  const vis = Array.from(panel.querySelectorAll('[data-media-alt]'))
    .filter(e => e.getBoundingClientRect().height > 0);
  const by = {};
  vis.forEach(e => { const c = (e.getAttribute('data-media-alt') || '').split(' - ')[0];
                     by[c] = (by[c] || 0) + 1; });
  const hero = panel.querySelector('[data-media-alt]');
  return {visible: vis.length, colours: Object.keys(by), counts: by,
          heroH: hero ? Math.round(hero.getBoundingClientRect().height) : 0,
          voidPx: Math.round(info.getBoundingClientRect().height
                             - panel.getBoundingClientRect().height)};
}"""


async def run(br, name, handle, w, h, mobile):
    ctx = await br.new_context(viewport={"width": w, "height": h},
                               device_scale_factor=2 if mobile else 1,
                               is_mobile=mobile, has_touch=mobile)
    pg = await ctx.new_page()
    await pg.goto(BASE % (handle, int(time.time())),
                  wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_selector("[data-clx-pair]", timeout=60000)
    await pg.wait_for_timeout(7000)
    await pg.add_style_tag(content=HIDE)

    bad = []
    for y in (0, 1800, 2600):
        await pg.evaluate("y => window.scrollTo(0, y)", y)
        await pg.wait_for_timeout(1000)
        gap = await pg.evaluate(BAR)
        if gap != 0:
            bad.append("bar %+dpx off the header at scroll %d" % (gap, y))
    await pg.evaluate("() => window.scrollTo(0, 0)")
    await pg.wait_for_timeout(800)

    g = await pg.evaluate(GALLERY)
    if len(g["colours"]) != 1:
        bad.append("gallery shows %d colours at once: %s" % (len(g["colours"]), g["colours"]))
    if g["heroH"] < 100:
        bad.append("hero collapsed to %dpx" % g["heroH"])
    if not mobile and g["visible"] < 7:
        bad.append("desktop gallery capped at %d photographs" % g["visible"])
    print("  %-4s %5dpx  %2d photos %-22s void %5dpx  %s"
          % (name, w, g["visible"], str(g["counts"]), g["voidPx"],
             "OK" if not bad else "; ".join(bad)))
    await ctx.close()
    return bad


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        fails = []
        for w, h, mobile in ((1920, 1080, False), (1440, 900, False), (390, 844, True)):
            print("\n%dx%d%s" % (w, h, "  (phone)" if mobile else ""))
            for name, handle in VERSIONS:
                fails += await run(br, name, handle, w, h, mobile)
        await br.close()
        print("\n%d problem(s)" % len(fails))


asyncio.run(main())
