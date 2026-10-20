# -*- coding: utf-8 -*-
"""All three versions: the prompt is there, nothing is ellipsised, the picker works."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BASE = "https://celestelamour.com/products/%s?preview_theme_id=146535022643&no_popup=1"
VERSIONS = [
    ("V1", "ultrasculpt-high-waisted-tummy-control-leggings"),
    ("V2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
    ("V3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"),
]

PROBE = """() => {
  const p = document.querySelector('.clx-pair__prompt');
  const cut = [];
  document.querySelectorAll('.clx-pair__lab,.clx-alo__chosen,.clx-pair__picked,.clx-pair__name')
    .forEach(e => { if (e.scrollWidth > e.clientWidth + 1) cut.push(e.innerText.trim()); });
  const sw = document.querySelector('.clx-alo__sw,.clx-dot,.clx-pair__card');
  return {
    prompt: p ? p.innerText.trim().slice(0, 48) : null,
    swatches: document.querySelectorAll('[data-clx-card="paid"]').length,
    swatchW: sw ? Math.round(sw.getBoundingClientRect().width) : null,
    clipped: cut,
    picked: Array.from(document.querySelectorAll('[data-clx-picked]'))
      .map(e => e.getAttribute('data-clx-picked') + '=' + e.innerText.trim()),
    firstGalleryAlt: (document.querySelector('[data-media-alt]') || {})
      .getAttribute ? document.querySelector('[data-media-alt]').getAttribute('data-media-alt') : null
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        for name, handle in VERSIONS:
            await pg.goto(BASE % handle, wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector("[data-clx-pair]", timeout=60000)
            await pg.wait_for_timeout(5000)
            print("%s  %s" % (name, json.dumps(await pg.evaluate(PROBE), ensure_ascii=False)))
        await br.close()


asyncio.run(main())
