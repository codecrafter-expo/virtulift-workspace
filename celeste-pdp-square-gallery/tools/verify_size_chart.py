# -*- coding: utf-8 -*-
"""The size chart after being brought in line with the live legging's.

One length control in the header strip, a Compare lengths link beside Product
Measurements, How To Measure still at the bottom, and the same link beside the Length
choice on the page itself.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BASE = ("https://celestelamour.com/products/%s"
        "?preview_theme_id=146535022643&no_popup=1&cb=%d")
VERSIONS = [("V1", "ultrasculpt-high-waisted-tummy-control-leggings"),
            ("V2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
            ("V3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0")]

PAGE = """() => {
  var link = document.querySelector('.clx-cmplink--page');
  var head = document.querySelector('.clx-lenhead');
  return {pageLink: link ? link.innerText.trim() : null,
          onLengthRow: !!(head && link && head.contains(link)),
          panelHidden: document.querySelector('[data-clx-cmp]').hidden};
}"""

CHART = """() => {
  var m = document.querySelector('.pdp-size-chart-modal');
  var t = (m.innerText || '').split(String.fromCharCode(10)).join(' | ');
  return {
    lengthControls: m.querySelectorAll('[data-size-chart-length-controls]').length,
    lengthPills: m.querySelectorAll('[data-size-chart-length-controls] button').length,
    inHeader: !!m.querySelector('.pdp-size-chart-controls [data-size-chart-length-controls]'),
    compareLink: !!m.querySelector('.clx-cmplink'),
    hasHowTo: t.indexOf('How To Measure') > -1,
    hasModelFit: t.indexOf('Model Fit') > -1,
    sizes: (t.match(/\b[0-9]?X?[SML]\b/g) || []).length
  };
}"""

IMG = """() => {
  var i = document.querySelector('[data-clx-cmp-img]');
  return {hidden: document.querySelector('[data-clx-cmp]').hidden,
          src: (i.getAttribute('src') || '').split('/').pop().split('?')[0],
          w: i.naturalWidth, h: i.naturalHeight};
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 900},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        for name, handle in VERSIONS:
            await pg.goto(BASE % (handle, int(time.time())),
                          wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector(".pdp-size-chart-modal", state="attached",
                                       timeout=60000)
            await pg.wait_for_timeout(6000)
            await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,"
                                           "#preview-bar-iframe{display:none !important}")
            print("\n=== %s" % name)
            print("  page    ", json.dumps(await pg.evaluate(PAGE), ensure_ascii=False))

            # the link on the page opens the picture
            await pg.evaluate("() => document.querySelector('.clx-cmplink--page').click()")
            await pg.wait_for_timeout(2500)
            print("  picture ", json.dumps(await pg.evaluate(IMG)))
            if name == "V3":
                await pg.screenshot(path="shots/compare_length.png")
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(900)

            # and the chart itself
            await pg.evaluate("""() => { var b = document.querySelector('[data-size-chart-open]');
                if (b) { b.scrollIntoView({block:'center'}); b.click(); } }""")
            await pg.wait_for_timeout(3000)
            print("  chart   ", json.dumps(await pg.evaluate(CHART)))
            if name == "V3":
                await pg.screenshot(path="shots/sizechart_after.png")
        await br.close()


asyncio.run(main())
