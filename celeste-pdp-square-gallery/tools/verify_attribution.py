# -*- coding: utf-8 -*-
"""Does the ad redirect keep the tracking intact?

Four things decide whether a purchase is attributed to the right ad:
  1 the utm parameters surviving the hop
  2 fbclid surviving, because that is what sets _fbc and carries Meta's click id
  3 Shopify's own session attribution - the landing page and referrer it stores on the
    FIRST load and later stamps on the order
  4 how many PageView events Meta receives, because two per click inflates the metric
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

OLD = "/products/ultrasculpt-everyday-legging-b2g1f-49-95"
V3 = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
ADQ = ("?utm_source=facebook&utm_medium=paid&utm_campaign=bronny-method"
       "&utm_content=wk3-ca-04&fbclid=IwTESTCLICKID123")

PROBE = """() => {
  var c = {};
  document.cookie.split(';').forEach(function (p) {
    var i = p.indexOf('='); if (i < 0) return;
    var k = p.slice(0, i).trim();
    if (/^_shopify|^_fbp|^_fbc|^_ga/.test(k)) c[k] = p.slice(i + 1).trim().slice(0, 46);
  });
  return {referrer: document.referrer, url: location.href, cookies: c};
}"""


async def run(br, label, start_url, referer):
    ctx = await br.new_context(viewport={"width": 390, "height": 844},
                               device_scale_factor=2, is_mobile=True, has_touch=True,
                               extra_http_headers={"referer": referer} if referer else None)
    pg = await ctx.new_page()
    pixel, pages = [], []
    pg.on("request", lambda r: (pixel.append(r.url)
                                if "facebook.com/tr" in r.url else None))
    pg.on("framenavigated", lambda f: (pages.append(f.url) if f == pg.main_frame else None))
    await pg.goto(start_url, wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_timeout(5000)
    # the pixel is gated behind Shopify's consent banner; a fresh browser never fires
    # anything until it is answered, so answer it the way a shopper would
    try:
        await pg.evaluate("""() => {
          var b = Array.from(document.querySelectorAll('button,a')).find(function (e) {
            return /accept|allow|agree/i.test((e.textContent || '').trim()); });
          if (b) b.click();
        }""")
    except Exception:
        pass
    await pg.wait_for_timeout(9000)
    r = await pg.evaluate(PROBE)
    pv = [u for u in pixel if "ev=PageView" in u]
    print("\n== %s" % label)
    print("   landed on      : %s" % ("V3" if V3 in r["url"] else "OLD"))
    print("   utm_campaign   : %s" % ("kept" if "bronny-method" in r["url"] else "LOST"))
    print("   fbclid         : %s" % ("kept" if "IwTESTCLICKID123" in r["url"] else "LOST"))
    print("   referrer seen  : %s" % (r["referrer"] or "(none)"))
    print("   Meta PageViews : %d" % len(pv))
    print("   navigations    : %d" % len(pages))
    print("   cookies        : %s" % json.dumps(r["cookies"]))
    await ctx.close()
    return r, len(pv)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        await run(br, "ad click -> OLD url (redirects)",
                  "https://celestelamour.com" + OLD + ADQ, "https://l.facebook.com/")
        await run(br, "ad click -> V3 url direct (control)",
                  "https://celestelamour.com" + V3 + ADQ, "https://l.facebook.com/")
        await br.close()


asyncio.run(main())
