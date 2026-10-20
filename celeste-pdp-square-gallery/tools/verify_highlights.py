# -*- coding: utf-8 -*-
"""The theme's Product Highlights accordion: four cards from the metafield, each
with a picture that loads AND the line of copy under it that used to be missing.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time
from playwright.async_api import async_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1&cb=%d" % int(time.time()))

PROBE = """() => {
  const grid = document.querySelector('[class^="ai-card-grid-"]');
  if (!grid) return {grid: false};
  return {grid: true,
    cards: Array.from(grid.querySelectorAll('[class^="ai-image-card-"]')).map(c => {
      const i = c.querySelector('img');
      const t = c.querySelector('[class^="ai-card-title-"]');
      const d = c.querySelector('[class^="ai-card-desc"], [class^="ai-card-description"]');
      return {title: t ? t.textContent.trim() : null,
              desc: d ? d.textContent.trim().slice(0, 40) : 'NO DESC ELEMENT',
              img: i ? (i.naturalWidth ? i.naturalWidth + 'x' + i.naturalHeight : 'FAILED')
                     : 'no img'};
    })};
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(7000)
        await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,"
                                       "#preview-bar-iframe{display:none !important}")
        # open every accordion item so the lazy pictures load
        await pg.evaluate("""() => document
            .querySelectorAll('[class^="ai-accordion-header-"]')
            .forEach(b => { if (b.getAttribute('aria-expanded') !== 'true') b.click(); })""")
        await pg.wait_for_timeout(2500)
        # the card pictures are lazy, so walk the grid through the viewport before
        # judging them - an image below the fold reports naturalWidth 0 and is not broken
        await pg.evaluate("""() => { const g = document.querySelector('[class^="ai-card-grid-"]');
          if (g) g.querySelectorAll('img').forEach(i => {
            i.loading = 'eager'; i.scrollIntoView({block: 'center'}); });
        }""")
        await pg.wait_for_timeout(4500)
        r = await pg.evaluate(PROBE)
        print(json.dumps(r, indent=2, ensure_ascii=False))
        bad = [c for c in r.get('cards', [])
               if 'NO DESC' in str(c['desc']) or c['img'] == 'FAILED']
        print("\ncards missing copy or picture: %d" % len(bad))
        el = await pg.query_selector('[class^="ai-card-grid-"]')
        if el:
            await el.scroll_into_view_if_needed()
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path="shots/theme_highlights_open.png")
        await br.close()

asyncio.run(main())
