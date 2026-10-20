# -*- coding: utf-8 -*-
"""The swatch rail's two arrows: each shows only when there is something that way."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1")

STATE = """() => Array.from(document.querySelectorAll('[data-clx-rail]')).map(r => {
  const s = r.querySelector('.clx-pair__cards');
  const vis = q => { const e = r.querySelector(q);
    return e ? getComputedStyle(e).opacity !== '0' : null; };
  return {left: Math.round(s.scrollLeft),
          hidden: Math.round(s.scrollWidth - s.clientWidth - s.scrollLeft),
          back: vis('[data-clx-railback]'), more: vis('[data-clx-railmore]')};
})"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-rail]", timeout=60000)
        await pg.wait_for_timeout(6000)
        await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,"
                                       "#preview-bar-iframe{display:none !important}")
        print("at rest        ", json.dumps(await pg.evaluate(STATE)))

        await pg.evaluate("() => document.querySelector('[data-clx-railmore]').click()")
        await pg.wait_for_timeout(1400)
        print("after > tap    ", json.dumps(await pg.evaluate(STATE)))
        await pg.evaluate("""() => {
          const e = document.querySelector('.clx-pair--alo');
          window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 70);
        }""")
        await pg.wait_for_timeout(900)
        await pg.screenshot(path="shots/v3_rail_arrows.png")

        await pg.evaluate("() => document.querySelector('[data-clx-railback]').click()")
        await pg.wait_for_timeout(1400)
        print("after < tap    ", json.dumps(await pg.evaluate(STATE)))
        await br.close()


asyncio.run(main())
