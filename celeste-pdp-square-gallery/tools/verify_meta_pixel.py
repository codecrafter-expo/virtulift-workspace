# -*- coding: utf-8 -*-
"""Is the Meta pixel actually sending events, and does the ad redirect change that?

The earlier check listened for facebook.com/tr on the PAGE. Shopify runs app pixels
inside the Web Pixels sandbox - a separate worker/iframe - so page-level listening can
miss every request it makes. This listens on the whole BROWSER CONTEXT instead, which
catches them wherever they come from, and also asks the page what fbq thinks it is.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

OLD = "/products/ultrasculpt-everyday-legging-b2g1f-49-95"
V3 = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
ADQ = "?utm_source=facebook&utm_medium=paid&utm_campaign=t&fbclid=IwTESTCLICK"

FBQ = """() => {
  var out = {fbq: typeof window.fbq, ids: [], queued: null, sandboxes: 0};
  try {
    if (window.fbq && window.fbq.getState) {
      var st = window.fbq.getState();
      out.ids = (st.pixels || []).map(function (p) { return p.id; });
    }
    if (window.fbq && window.fbq.queue) out.queued = window.fbq.queue.length;
  } catch (e) { out.err = String(e).slice(0, 60); }
  out.sandboxes = document.querySelectorAll(
    'iframe[name*="web-pixel"], iframe[src*="web-pixel"]').length;
  return out;
}"""


async def run(br, label, url):
    ctx = await br.new_context(viewport={"width": 390, "height": 844},
                               device_scale_factor=2, is_mobile=True, has_touch=True,
                               extra_http_headers={"referer": "https://l.facebook.com/"})
    seen = []
    ctx.on("request", lambda r: seen.append(r.url) if "facebook.com" in r.url else None)
    pg = await ctx.new_page()
    await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_timeout(4000)
    try:
        await pg.evaluate("""() => {
          var b = Array.from(document.querySelectorAll('button,a')).find(function (e) {
            return /accept|allow|agree/i.test((e.textContent || '').trim()); });
          if (b) b.click(); }""")
    except Exception:
        pass
    await pg.wait_for_timeout(9000)
    st = await pg.evaluate(FBQ)
    ev = {}
    for u in seen:
        if "/tr" in u:
            for part in u.split("?", 1)[-1].split("&"):
                if part.startswith("ev="):
                    ev[part[3:]] = ev.get(part[3:], 0) + 1
    print("\n== %s" % label)
    print("   facebook.com requests : %d" % len(seen))
    print("   pixel events sent     : %s" % (json.dumps(ev) if ev else "none"))
    print("   window.fbq            : %s   pixel ids: %s" % (st["fbq"], st["ids"] or "-"))
    print("   web-pixel sandboxes   : %d" % st["sandboxes"])
    await ctx.close()
    return ev


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        a = await run(br, "ad click -> OLD url (redirects to V3)",
                      "https://celestelamour.com" + OLD + ADQ)
        b = await run(br, "ad click -> V3 url direct (control)",
                      "https://celestelamour.com" + V3 + ADQ)
        print("\nPageView  redirect=%d  direct=%d" % (a.get("PageView", 0),
                                                      b.get("PageView", 0)))
        await br.close()


asyncio.run(main())
