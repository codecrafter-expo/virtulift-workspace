# -*- coding: utf-8 -*-
"""Does the announcement bar say the right thing, on ONE line, at every width?

    python tools/verify_banner.py

The owner's ask, 2026-10-26: the bar reads
"Early Black Friday Sale - Buy 1, Get 1 Free + Free Shipping", and all of it is visible
on one line on a phone and on a desktop. The bar is already white-space:nowrap, so the
failure mode is not wrapping - it is the text running past the bar and being clipped.
scrollWidth against clientWidth is what catches that; a screenshot does not, because the
overflow is simply not drawn.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots", "banner")
U = ("https://celestelamour.com/products/"
     "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1")
WANT = "EARLY BLACK FRIDAY SALE - BUY 1, GET 1 FREE + FREE SHIPPING"
# the narrow end of real phones through to a wide desktop
CASES = [("iphone-se", 320, 568, True), ("iphone-12-mini", 360, 780, True),
         ("iphone-14", 390, 844, True), ("iphone-pro-max", 430, 932, True),
         ("tablet", 768, 1024, False), ("desktop", 1440, 900, False)]
JS = """() => {
  const bar = document.querySelector('.clx-annc');
  const inn = bar && bar.querySelector('.clx-annc__in');
  const msg = bar && bar.querySelector('.clx-annc__msg');
  if (!bar || !msg) return null;
  const r = bar.getBoundingClientRect();
  return {
    text: (bar.innerText || '').replace(/\s+/g, ' ').trim(),
    barH: Math.round(r.height),
    lines: Math.round(r.height - 18) > 20 ? 2 : 1,
    msgScroll: Math.round(msg.scrollWidth),
    msgClient: Math.round(msg.clientWidth),
    innScroll: Math.round(inn.scrollWidth),
    innClient: Math.round(inn.clientWidth),
    fontSize: getComputedStyle(msg).fontSize
  };
}"""


def main():
    os.makedirs(SHOTS, exist_ok=True)
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        for label, w, h, mob in CASES:
            ctx = b.new_context(viewport={"width": w, "height": h},
                                is_mobile=mob, has_touch=mob)
            pg = ctx.new_page()
            for attempt in range(3):
                try:
                    pg.goto(U, wait_until="domcontentloaded", timeout=90000)
                    pg.wait_for_selector(".clx-annc", state="attached", timeout=45000)
                    break
                except Exception:
                    if attempt == 2:
                        raise SystemExit("%s: would not load" % label)
                    print("      (slow load, retrying)")
            pg.wait_for_timeout(2500)
            d = pg.evaluate(JS)

            says_it = d["text"].upper() == WANT
            # the message must not be wider than the room it has
            fits = d["msgScroll"] <= d["msgClient"] + 1 and \
                   d["innScroll"] <= d["innClient"] + 1
            good = says_it and fits
            if not good:
                ok = False
            print("\n%s %-15s %dx%d  font %s"
                  % ("OK  " if good else "FAIL", label, w, h, d["fontSize"]))
            print("      says          : %s" % d["text"])
            print("      matches ask   : %s" % ("yes" if says_it else "NO"))
            print("      text %4dpx in %4dpx of bar : %s"
                  % (d["msgScroll"], d["msgClient"],
                     "fits" if fits else "CLIPPED, %dpx too wide"
                     % (d["msgScroll"] - d["msgClient"])))
            print("      bar height    : %dpx" % d["barH"])
            pg.screenshot(path=os.path.join(SHOTS, "%s.png" % label),
                          clip={"x": 0, "y": 0, "width": w, "height": 140})
            ctx.close()
        b.close()
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
