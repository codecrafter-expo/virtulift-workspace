import celeste_qa_ua  # noqa: F401  -- tags store requests as CelesteQAbot so Shopify files test runs as bots
import asyncio, json, sys
from playwright.async_api import async_playwright
TC = "https://www.trueclassictees.com/products/black-triblend-long-sleeve"
CL = "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146164154419"
async def go(p, url, w, h, name, mobile):
    b = await p.chromium.launch(headless=True)
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mobile else 1,
        is_mobile=mobile, has_touch=mobile,
        user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1" if mobile else
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"))
    pg = await ctx.new_page()
    try:
        r = await pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        await pg.wait_for_timeout(6000)
        info = await pg.evaluate("""() => ({title: document.title, theme: (window.Shopify&&Shopify.theme)?{id:Shopify.theme.id, role:Shopify.theme.role, name:Shopify.theme.name}:null,
          pps: !!document.querySelector('product-pack-selector'), pc: !!document.querySelector('product-colors'), tcp: !!document.querySelector('t-custom-pack'),
          clx: !!document.querySelector('.clx-pk'), w: innerWidth})""")
        print(name, r.status if r else None, json.dumps(info))
        await pg.screenshot(path=f"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/shots/_probe_{name}.png")
    except Exception as e:
        print(name, "ERR", e)
    await b.close()
async def main():
    async with async_playwright() as p:
        await asyncio.gather(go(p, TC, 390, 844, "tc_m", True), go(p, CL, 390, 844, "cl_m", True),
                             go(p, TC, 1440, 900, "tc_d", False), go(p, CL, 1440, 900, "cl_d", False))
asyncio.run(main())
