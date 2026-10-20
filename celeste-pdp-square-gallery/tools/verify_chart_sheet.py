# -*- coding: utf-8 -*-
"""The size chart sheet: its title is on screen, and on a phone it is 70% tall.

The theme sized .pdp-size-chart-body in fixed pixels from a one-row header. A three-row
header made header + body taller than the drawer, and the 59px that did not fit were the
title and the close button, off the top of the screen.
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

P = """() => {
  var m = document.querySelector('.pdp-size-chart-modal');
  var d = m.querySelector('.pdp-size-chart-drawer');
  var h = m.querySelector('.pdp-size-chart-header');
  var b = m.querySelector('.pdp-size-chart-body');
  var t = m.querySelector('.pdp-size-chart-title');
  var x = m.querySelector('.pdp-size-chart-close');
  var dr = d.getBoundingClientRect(), tr = t.getBoundingClientRect(),
      xr = x.getBoundingClientRect();
  return {vh: innerHeight,
          drawerTop: Math.round(dr.top), drawerH: Math.round(dr.height),
          pct: Math.round(dr.height / innerHeight * 100),
          overflow: d.scrollHeight - d.clientHeight,
          titleTop: Math.round(tr.top), titleVisible: tr.top >= dr.top - 1 && tr.bottom <= dr.bottom,
          closeVisible: xr.top >= dr.top - 1 && xr.bottom <= dr.bottom,
          headerH: Math.round(h.getBoundingClientRect().height),
          bodyScrolls: b.scrollHeight > b.clientHeight};
}"""


async def check(br, name, handle, w, h, mobile):
    ctx = await br.new_context(viewport={"width": w, "height": h},
                               device_scale_factor=2 if mobile else 1,
                               is_mobile=mobile, has_touch=mobile)
    pg = await ctx.new_page()
    await pg.goto(BASE % (handle, int(time.time())),
                  wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_selector(".pdp-size-chart-modal", state="attached", timeout=60000)
    await pg.wait_for_timeout(6000)
    await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,"
                                   "#preview-bar-iframe{display:none !important}")
    await pg.evaluate("""() => { var b = document.querySelector('[data-size-chart-open]');
        if (b) { b.scrollIntoView({block:'center'}); b.click(); } }""")
    await pg.wait_for_timeout(2800)
    r = await pg.evaluate(P)
    bad = []
    if not r["titleVisible"]:
        bad.append("title off the sheet (top %d vs sheet %d)" % (r["titleTop"], r["drawerTop"]))
    if not r["closeVisible"]:
        bad.append("close button off the sheet")
    if r["overflow"] > 1:
        bad.append("sheet overflows by %dpx" % r["overflow"])
    if mobile and not (66 <= r["pct"] <= 74):
        bad.append("sheet is %d%% of the screen, wanted 70" % r["pct"])
    print("  %-4s %5dpx  sheet %4dpx (%3d%%)  header %3d  body scrolls %-5s  %s"
          % (name, w, r["drawerH"], r["pct"], r["headerH"], r["bodyScrolls"],
             "OK" if not bad else "; ".join(bad)))
    if name == "V3" and mobile:
        await pg.screenshot(path="shots/sizechart_sheet.png")
    await ctx.close()
    return bad


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        fails = []
        for w, h, mobile in ((390, 844, True), (1440, 900, False)):
            print("\n%dx%d%s" % (w, h, "  (phone)" if mobile else ""))
            for name, handle in VERSIONS:
                fails += await check(br, name, handle, w, h, mobile)
        await br.close()
        print("\n%d problem(s)" % len(fails))


asyncio.run(main())
