"""Reconnaissance for the live rewrite test: can CelesteQAbot reach the PDP, and
what are the real controls on it?

    python -I qa_recon.py

Tags every store request as CelesteQAbot per the standing instruction, so this
run is filed as a bot session and never counts as a shopper.
"""
import os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401  - rewrites the UA on store requests
from playwright.sync_api import sync_playwright

PDP = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
ORIGINS = ["https://celestelamour.com", "https://5k20rb-1r.myshopify.com"]
OUT = os.path.dirname(os.path.abspath(__file__))


def probe(page, origin):
    url = origin + PDP
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
    except Exception as e:
        return {"origin": origin, "ok": False, "why": str(e)[:120]}
    status = resp.status if resp else None
    page.wait_for_timeout(6000)
    title = page.title()
    body = page.evaluate("document.body.innerText.slice(0,400)")
    blocked = any(s in body.lower() for s in
                  ("just a moment", "attention required", "cloudflare",
                   "access denied", "enable javascript and cookies"))
    return {"origin": origin, "ok": status == 200 and not blocked,
            "status": status, "blocked": blocked,
            "title": title[:80], "snippet": body[:160].replace("\n", " | ")}


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(headless=True)
        ctx = br.new_context(viewport={"width": 1280, "height": 1600})
        page = ctx.new_page()

        reachable = None
        for origin in ORIGINS:
            r = probe(page, origin)
            print("%-38s ok=%-5s status=%s blocked=%s  %s"
                  % (origin, r["ok"], r.get("status"), r.get("blocked"), r.get("title", r.get("why"))))
            if r["ok"] and reachable is None:
                reachable = origin
        print("")
        if not reachable:
            print("NO ORIGIN REACHABLE as CelesteQAbot - stopping.")
            br.close()
            return 1

        print("using %s" % reachable)
        page.goto(reachable + PDP, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(8000)
        page.screenshot(path=os.path.join(OUT, "qa-00-pdp-recon.png"), full_page=False)

        info = page.evaluate("""() => {
          const vis = e => e.offsetParent !== null;
          const pick = sel => [...document.querySelectorAll(sel)].filter(vis).slice(0,28).map(e => ({
             tag:e.tagName, id:e.id||null,
             cls:(e.className||'').toString().slice(0,60),
             txt:(e.innerText||e.value||'').trim().slice(0,45).replace(/\\n+/g,' '),
             name:e.getAttribute('name')||null,
             dataset:Object.keys(e.dataset||{}).slice(0,4)
          }));
          return {
            title: document.title,
            forms: [...document.querySelectorAll('form[action*="/cart/add"]')].length,
            buttons: pick('button'),
            swatches: pick('[class*=swatch],[class*=color],[data-color],[class*=hl-]').slice(0,22),
            selects: pick('select'),
            offerish: pick('[class*=offer],[class*=tier],[class*=bundle],[class*=pack]').slice(0,16)
          };
        }""")
        import json
        print(json.dumps(info, indent=1)[:5200])
        br.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
