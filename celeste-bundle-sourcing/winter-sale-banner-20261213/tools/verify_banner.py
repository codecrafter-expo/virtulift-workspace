"""What the live bar now says, and whether it still fits on one line."""
import json
import celeste_qa_ua  # noqa: F401  CelesteQAbot
from playwright.sync_api import sync_playwright
ORIGIN = "https://5k20rb-1r.myshopify.com"
PATH = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
READ = """() => {
  const msg = document.querySelector('.clx-annc__msg');
  if (!msg) return {found: false};
  const cs = getComputedStyle(msg);
  const bar = document.querySelector('.clx-annc');
  return {found: true,
          text: msg.textContent.replace(/\\s+/g, ' ').trim(),
          fontSize: cs.fontSize,
          scrollWidth: msg.scrollWidth, clientWidth: msg.clientWidth,
          barWidth: bar ? Math.round(bar.getBoundingClientRect().width) : null,
          msgRight: Math.round(msg.getBoundingClientRect().right),
          clipped: msg.scrollWidth > msg.clientWidth + 1};
}"""
out = {"origin": ORIGIN, "botLabel": "CelesteQAbot", "widths": []}
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    for w in (320, 360, 390, 430, 1440):
        ctx = b.new_context(user_agent=UA, viewport={"width": w, "height": 900},
                            is_mobile=(w < 500), has_touch=(w < 500), service_workers="block")
        page = ctx.new_page(); page.set_default_timeout(60000)
        try:
            page.goto(ORIGIN + PATH, wait_until="domcontentloaded", timeout=120000)
            page.wait_for_selector(".clx-annc__msg", timeout=45000)
            page.wait_for_timeout(1200)
            r = page.evaluate(READ); r["viewport"] = w
            out["widths"].append(r)
            print("%5dpx  %-52r @%-7s %4d/%-4d px  bar=%s  %s"
                  % (w, r.get("text"), r.get("fontSize"), r.get("scrollWidth") or 0,
                     r.get("clientWidth") or 0, r.get("barWidth"),
                     "*** CLIPPED ***" if r.get("clipped") else "fits"))
            if w == 390:
                page.locator(".clx-annc").screenshot(path="winter-banner-390.png")
        except Exception as e:
            print("%5dpx  FAILED %s" % (w, str(e)[:70]))
            out["widths"].append({"viewport": w, "error": str(e)[:160]})
        ctx.close()
    b.close()
seen = [r for r in out["widths"] if r.get("found")]
out["passed"] = bool(seen) and all(("Winter Sale" in r["text"] and "Black Friday" not in r["text"]
                                    and not r["clipped"]) for r in seen)
open("winter-verify.json", "w").write(json.dumps(out, indent=1) + "\n")
print("")
print("PASS: Winter Sale on every width, nothing clipped" if out["passed"] else "LOOK AGAIN")
