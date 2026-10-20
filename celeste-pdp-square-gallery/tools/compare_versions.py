# -*- coding: utf-8 -*-
"""Three versions, three scroll positions, stitched side by side.

    python tools/compare_versions.py

Writes shots/COMPARE_fold.png, COMPARE_choose.png and COMPARE_crosssell.png - each one
V1 | V2 | V3 at the same point in the page, so the three can be read against each other.
The third stop is found rather than guessed: it scrolls to the cross-sell section itself,
which sits at a different height in each version.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots")
THEME = 146535022643
W, H = 390, 844
VERSIONS = [
    ("V1  photo cards", "ultrasculpt-high-waisted-tummy-control-leggings"),
    ("V2  colour dots", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
    ("V3  colour first + delivery", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"),
]
STOPS = ["fold", "choose", "crosssell"]


async def shoot(pg, tag, name):
    await pg.wait_for_timeout(1200)
    await pg.screenshot(path=os.path.join(SHOTS, "cmp_%s_%s.png" % (name, tag)))


async def capture(br, label, handle, name):
    ctx = await br.new_context(viewport={"width": W, "height": H},
                               device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = await ctx.new_page()
    url = ("https://celestelamour.com/products/%s?preview_theme_id=%d&no_popup=1"
           % (handle, THEME))
    await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_selector(".pdp-image-grid .pdp-media-item", timeout=45000)
    await pg.wait_for_timeout(4500)
    for sel in ("button:has-text('Decline')",):
        try:
            b = pg.locator(sel).first
            if await b.is_visible():
                await b.click(timeout=4000)
                await pg.wait_for_timeout(1000)
        except Exception:
            pass
    # hide the preview bar so the three line up
    await pg.evaluate("""() => {
      document.querySelectorAll('#preview-bar-iframe, .shopify-preview-bar')
        .forEach(e => e.style.display = 'none'); }""")

    await shoot(pg, "fold", name)

    # the buying decision: whatever sits just above Add to bag
    await pg.evaluate("""() => { const t = document.querySelector('[data-clx-atc]');
      if (t) window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 620); }""")
    await shoot(pg, "choose", name)

    await pg.evaluate("""() => { const t = document.querySelector(
      '.pdp-cross-sell-tabs-section, [class*="cross-sell"]');
      if (t) window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 60); }""")
    await shoot(pg, "crosssell", name)
    await ctx.close()


def stitch(tag, labels):
    gap, head = 18, 34
    ims = [Image.open(os.path.join(SHOTS, "cmp_%s_%s.png" % (n, tag)))
           for n in ("v1", "v2", "v3")]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 3 + gap * 2, h + head), "#ffffff")
    d = ImageDraw.Draw(out)
    for i, im in enumerate(ims):
        x = i * (w + gap)
        out.paste(im, (x, head))
        d.text((x + 10, 10), labels[i], fill="#121212")
        d.rectangle([x, head, x + w - 1, head + h - 1], outline="#DDDDDD")
    path = os.path.join(SHOTS, "COMPARE_%s.png" % tag)
    out.save(path)
    print("  %s  %sx%s" % (os.path.basename(path), out.size[0], out.size[1]))


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for (label, handle), name in zip(VERSIONS, ("v1", "v2", "v3")):
            print("capturing %s ..." % label)
            await capture(br, label, handle, name)
        await br.close()
    print("stitching:")
    for tag in STOPS:
        stitch(tag, [v[0] for v in VERSIONS])


asyncio.run(main())
