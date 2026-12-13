"""Is the storefront serving the new sb-cart.js, and does the bra card say Winter Sale?"""
import json
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ORIGIN = "https://5k20rb-1r.myshopify.com"
PATH = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
CHECK = """async () => {
  const link = [...document.querySelectorAll('script[src]')].map(s => s.src)
      .find(h => h.includes('sb-cart.js'));
  if (!link) return {found: false};
  const r = await fetch(link);
  const js = await r.text();
  const grab = (s) => { const i = js.indexOf(s); return i < 0 ? null
      : js.slice(Math.max(0, i - 90), i + 60).replace(/\\s+/g, ' '); };
  return {found: true, href: link, bytes: js.length,
          hasWinter: js.includes('sb-bras__event">Winter Sale<'),
          hasBlackFriday: /sb-bras__event">Black Friday</.test(js),
          kicker: grab('sb-bras__kicker')};
}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    ctx = b.new_context(user_agent=UA, viewport={"width": 390, "height": 850},
                        is_mobile=True, has_touch=True, service_workers="block")
    page = ctx.new_page(); page.set_default_timeout(60000)
    page.goto(ORIGIN + PATH, wait_until="domcontentloaded", timeout=120000)
    page.wait_for_timeout(2000)
    res = page.evaluate(CHECK)
    print(json.dumps(res, indent=1)[:1200])
    open("cart-asset-verify.json", "w").write(json.dumps(res, indent=1) + "\n")
    b.close()
print("")
print("PASS: the served cart script says Winter Sale and no Black Friday"
      if res.get("hasWinter") and not res.get("hasBlackFriday") else "LOOK AGAIN")
