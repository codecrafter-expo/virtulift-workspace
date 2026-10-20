# -*- coding: utf-8 -*-
"""The ad redirect: does the old URL land on V3, and do the ad parameters survive?

Also checks the two things that make it safe rather than merely working - that the escape
hatch reaches the original page, and that Back does not bounce.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

OLD = "/products/ultrasculpt-everyday-legging-b2g1f-49-95"
NEW = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
PREVIEW = "preview_theme_id=146535022643"

CASES = [
    ("plain",            ""),
    ("with ad params",   "&utm_source=fb&utm_medium=cpc&utm_campaign=bronny&fbclid=ABC123"),
    ("escape hatch",     "&noredirect=1"),
]


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        bad = []
        for label, extra in CASES:
            ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                       device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            url = ("https://celestelamour.com" + OLD + "?" + PREVIEW
                   + "&no_popup=1&cb=%d" % int(time.time()) + extra)
            await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_timeout(5000)
            final = pg.url
            on_v3 = NEW in final
            kept = [k for k in ("utm_source=fb", "utm_campaign=bronny", "fbclid=ABC123")
                    if k in final]
            want_v3 = (label != "escape hatch")
            ok = (on_v3 == want_v3)
            print("  %-16s -> %-3s  params kept: %d  %s"
                  % (label, "V3" if on_v3 else "old", len(kept), "OK" if ok else "WRONG"))
            if not ok:
                bad.append(label)
            if label == "with ad params":
                print("       %s" % final)
                if len(kept) != 3:
                    bad.append("ad parameters dropped")
            await ctx.close()

        # Back must return to where the shopper came from, not bounce
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto("https://celestelamour.com/?" + PREVIEW,
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(2500)
        await pg.goto("https://celestelamour.com" + OLD + "?" + PREVIEW + "&no_popup=1",
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5000)
        await pg.go_back()
        await pg.wait_for_timeout(3000)
        back_ok = OLD not in pg.url and NEW not in pg.url
        print("  %-16s -> %s  %s" % ("back button", pg.url.split("?")[0],
                                     "OK" if back_ok else "BOUNCES"))
        if not back_ok:
            bad.append("back bounces")
        await ctx.close()
        await br.close()
        print("\n%d problem(s) %s" % (len(bad), bad or ""))


asyncio.run(main())
