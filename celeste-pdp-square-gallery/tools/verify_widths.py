# -*- coding: utf-8 -*-
"""Does the page fill the screen at every width, and is mobile left alone?

    python tools/verify_widths.py

The fault this guards: the theme gives the two panels their two-column widths at its
`lg:` breakpoint (768px here) while the shell only becomes a row at 1024, so for 256px
of viewport the page sat in a 66%/34% column with the rest blank.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = ("https://celestelamour.com/products/"
     "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1")
# width -> how the page should be laid out there
ONE_COL = [390, 430, 600, 767, 768, 820, 900, 1000, 1023]
TWO_COL = [1024, 1280, 1440]


def main():
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 768, "height": 1000})
        pg = ctx.new_page()
        pg.goto(U, wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_selector("[data-clx-pair]", state="attached", timeout=60000)
        pg.wait_for_timeout(3000)

        for w in ONE_COL + TWO_COL:
            pg.set_viewport_size({"width": w, "height": 1000})
            pg.wait_for_timeout(700)
            d = pg.evaluate("""() => {
              const g = s => { const e = document.querySelector(s);
                return e ? Math.round(e.getBoundingClientRect().width) : null; };
              return {media: g('.pdp-media-panel'), info: g('.pdp-info-panel'),
                      scrollW: document.documentElement.scrollWidth};
            }""")
            two = w in TWO_COL
            if two:
                # side by side: neither panel owns the whole line
                good = d["media"] < w * 0.8 and d["info"] < w * 0.6
                want = "two columns"
            else:
                # one column that actually fills the page (48px of side padding)
                good = (d["media"] == d["info"]) and d["media"] >= w - 60
                want = "one full-width column"
            if d["scrollW"] > w + 2:
                good = False
            if not good:
                ok = False
            print("%s vw %4d  media %4s  info %4s  scrollW %4d   %s"
                  % ("OK  " if good else "FAIL", w, d["media"], d["info"],
                     d["scrollW"], want))
        ctx.close(); b.close()
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
