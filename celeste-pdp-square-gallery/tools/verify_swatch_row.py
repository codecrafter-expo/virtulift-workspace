# -*- coding: utf-8 -*-
"""Six swatches, one row, no scrolling, and a tap target worth tapping.

Also: a swatch click must never move the page. scrollIntoView walks every scrollable
ancestor, so the colour row under the gallery used to drag the shopper down to the colour
step while they were looking at photographs.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1&cb=%d")

ROW = """() => {
  var out = [];
  document.querySelectorAll('[data-clx-rail] .clx-pair__cards').forEach(function (g) {
    var sws = Array.from(g.querySelectorAll('.clx-alo__sw'));
    var tops = {};
    sws.forEach(function (b) { tops[Math.round(b.getBoundingClientRect().top)] = 1; });
    var r = sws[0].getBoundingClientRect();
    out.push({count: sws.length, rows: Object.keys(tops).length,
              size: Math.round(r.width) + 'x' + Math.round(r.height),
              square: Math.abs(r.width - r.height) <= 1,
              scrolls: g.scrollWidth > g.clientWidth + 1});
  });
  return out;
}"""


async def check(br, w, h, mobile):
    ctx = await br.new_context(viewport={"width": w, "height": h},
                               device_scale_factor=2 if mobile else 1,
                               is_mobile=mobile, has_touch=mobile)
    pg = await ctx.new_page()
    await pg.goto(URL % int(time.time()), wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_selector("[data-clx-rail]", timeout=60000)
    await pg.wait_for_timeout(6500)
    await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,"
                                   "#preview-bar-iframe{display:none !important}")
    bad = []
    for i, r in enumerate(await pg.evaluate(ROW)):
        if r["rows"] != 1:
            bad.append("rail %d is on %d rows" % (i, r["rows"]))
        if r["scrolls"]:
            bad.append("rail %d scrolls" % i)
        if not r["square"]:
            bad.append("rail %d swatch is %s" % (i, r["size"]))
        # The owner chose one row per column over a bigger swatch: six circles across a
        # half-width card cannot reach 30px on a phone. Below 20 is a genuine fault.
        if int(r["size"].split("x")[0]) < 20:
            bad.append("rail %d swatch only %s" % (i, r["size"]))
        if i == 0:
            print("  %5dpx  %d swatches, %d row, %s%s"
                  % (w, r["count"], r["rows"], r["size"],
                     "" if not bad else "   " + "; ".join(bad)))

    # the colour row under the gallery must not move the page
    before = await pg.evaluate("() => Math.round(window.scrollY)")
    moved = await pg.evaluate("""() => { var b = document.querySelector(
        '[data-clx-browse] , [data-clx-browse-root] [data-clx-browse]');
        if (!b) return 'no browse row'; b.click(); return 'clicked'; }""")
    await pg.wait_for_timeout(1800)
    after = await pg.evaluate("() => Math.round(window.scrollY)")
    if moved == "clicked" and abs(after - before) > 2:
        bad.append("page jumped %dpx on a swatch click" % (after - before))
    print("        colour row click: %s, page moved %dpx" % (moved, after - before))
    if mobile:
        await pg.evaluate("""() => { var e = document.querySelector('.clx-pair--alo');
            window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 70); }""")
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path="shots/swatch_row_%d.png" % w)
    await ctx.close()
    return bad


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        fails = []
        for w, h, mobile in ((390, 844, True), (768, 1024, False), (1440, 900, False)):
            fails += await check(br, w, h, mobile)
        await br.close()
        print("\n%d problem(s)" % len(fails))


asyncio.run(main())
