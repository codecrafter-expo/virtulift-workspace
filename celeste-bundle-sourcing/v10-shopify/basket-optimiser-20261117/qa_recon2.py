"""Dump the V10 PDP's buy box so the purchase script can be written against it.

    python qa_recon2.py
"""
import json, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
OUT = os.path.dirname(os.path.abspath(__file__))

JS = r"""() => {
  const vis = e => e.offsetParent !== null && e.getBoundingClientRect().height > 0;
  const d = e => ({tag:e.tagName,
                   cls:(e.className||'').toString().slice(0,70),
                   txt:(e.innerText||'').trim().slice(0,50).replace(/\s+/g,' '),
                   data:Object.keys(e.dataset||{}).slice(0,5),
                   name:e.getAttribute('name')||null,
                   value:e.getAttribute('value')||null,
                   aria:e.getAttribute('aria-label')||null});
  const all = [...document.querySelectorAll('button,[role=button],select,input,label,a[href*="cart"]')].filter(vis);
  const form = document.querySelector('form[action*="/cart/add"]');
  return {
    buttonCount: all.length,
    controls: all.map(d),
    formInputs: form ? [...form.querySelectorAll('input,select')].map(e =>
        ({name:e.name, type:e.type, value:(e.value||'').slice(0,40)})) : [],
    bodyText: document.body.innerText.replace(/\n{2,}/g,'\n').slice(0, 2500)
  };
}"""


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(headless=True)
        page = br.new_context(viewport={"width": 1280, "height": 2200}).new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(9000)
        for _ in range(6):
            page.mouse.wheel(0, 900)
            page.wait_for_timeout(700)
        page.wait_for_timeout(3000)
        info = page.evaluate(JS)
        with open(os.path.join(OUT, "qa-recon2.json"), "w", encoding="utf-8") as fh:
            json.dump(info, fh, indent=1)
        page.screenshot(path=os.path.join(OUT, "qa-01-pdp-full.png"), full_page=True)
        br.close()

    print("controls found: %d" % info["buttonCount"])
    print("cart form inputs: %s" % json.dumps(info["formInputs"])[:400])
    print("")
    seen = set()
    for c in info["controls"]:
        key = (c["cls"][:40], c["txt"][:28])
        if key in seen:
            continue
        seen.add(key)
        if c["txt"] or c["data"] or c["aria"]:
            print("  %-9s %-42s %-28s %s" % (c["tag"], c["cls"][:42], c["txt"][:28],
                                             ",".join(c["data"]) or (c["aria"] or "")[:22]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
