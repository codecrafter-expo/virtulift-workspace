# -*- coding: utf-8 -*-
"""Every block in the info panel should sit the same distance below the one before it.

The measurements strip used to sit 35px above Delivery against 21px everywhere else,
because an empty `.main-product__block` between them carried a bottom margin.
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

GAPS = """() => {
  const blocks = Array.from(
      document.querySelectorAll('.m-product-info--wrapper .main-product__block'))
    .filter(e => e.getBoundingClientRect().height > 0);
  const out = [];
  for (let i = 1; i < blocks.length; i++) {
    const a = blocks[i - 1].getBoundingClientRect();
    const b = blocks[i].getBoundingClientRect();
    out.push({block: (blocks[i].className || '').toString()
                       .replace('main-product__block', '').trim().split(/\s+/)[0] || '?',
              gap: Math.round(b.top - a.bottom)});
  }
  return out;
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        for name, handle in VERSIONS:
            await pg.goto(BASE % (handle, int(time.time())),
                          wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector(".pdp-size-option-block", timeout=60000)
            await pg.wait_for_timeout(5500)
            # the measurements strip only renders once a size is chosen
            await pg.evaluate("""() => { const b = document.querySelector(
                '.pdp-size-option-block .pdp-size-btn:not([disabled])'); if (b) b.click(); }""")
            await pg.wait_for_timeout(2500)
            rows = await pg.evaluate(GAPS)
            gaps = [r["gap"] for r in rows]
            print("\n%s  gaps: %s" % (name, gaps))
            for r in rows:
                flag = "  <- odd one out" if r["gap"] not in (21,) else ""
                print("   %-28s %4d%s" % (r["block"][:28], r["gap"], flag))
        await br.close()


asyncio.run(main())
