# -*- coding: utf-8 -*-
"""The duplicate on its OWN assigned template - no ?view= override, the real thing."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import verify as V  # noqa: E402

HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings"
URL = "https://celestelamour.com/products/%s?preview_theme_id=%d&no_popup=1" % (HANDLE, V.THEME)
LIVE = "https://celestelamour.com/products/%s?no_popup=1" % HANDLE


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        V.show("DUPLICATE / preview theme / mobile 390",
               await V.probe(ctx, URL, "dup_m390", 390, 844))
        V.show("DUPLICATE / PUBLISHED theme / mobile 390 (fallback check)",
               await V.probe(ctx, LIVE, "dup_live_m390", 390, 844))
        await ctx.close()
        ctx = await br.new_context(viewport={"width": 1440, "height": 900})
        V.show("DUPLICATE / preview theme / desktop 1440",
               await V.probe(ctx, URL, "dup_d1440", 1440, 900))
        await br.close()

asyncio.run(main())
