# -*- coding: utf-8 -*-
"""Same template, the OTHER legging - the template must not be hard-wired to one product."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import verify as V  # noqa: E402

URL = ("https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-"
       "lifting-tummy-control-pocket-shaping-training-leggings"
       "?preview_theme_id=%d&view=square-hero&no_popup=1" % V.THEME)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        V.show("SCRUNCH / mobile 390", await V.probe(ctx, URL, "scrunch_m390", 390, 844))
        await br.close()

asyncio.run(main())
