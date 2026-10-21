# -*- coding: utf-8 -*-
"""Add to bag at three widths and say where the shopper ends up.

    python tools/verify_drawer.py

The contract, set by the owner 2026-10-21:
  phone  (<768)  unchanged - the add leaves for the Halara bag page
  tablet (>=768) stays on the PDP and a drawer slides in
  desktop        the same

It adds the way a shopper does - pick a size, press the button - because the whole
mechanism under test is which fetch the page uses, and calling the endpoint directly
would skip it.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots", "drawer")
U = ("https://celestelamour.com/products/"
     "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1")
CASES = [("mobile-390", 390, 844, "page"),
         ("tablet-768", 768, 1024, "drawer"),
         ("tablet-1024", 1024, 1200, "drawer"),
         ("desktop-1440", 1440, 900, "drawer")]


def main():
    os.makedirs(SHOTS, exist_ok=True)
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h, want in CASES:
            ctx = b.new_context(viewport={"width": w, "height": h},
                                is_mobile=(w < 768), has_touch=(w < 768))
            pg = ctx.new_page()
            pg.goto(U, wait_until="domcontentloaded", timeout=90000)
            pg.wait_for_selector("[data-clx-pair]", state="attached", timeout=60000)
            pg.wait_for_timeout(3000)

            has_bag = pg.evaluate("!!document.querySelector('[data-sb-cart]')")
            pg.query_selector(".pdp-size-btn").click()
            pg.wait_for_timeout(900)
            pg.query_selector(".pdp-main-atc-button").click()
            pg.wait_for_timeout(8000)

            d = pg.evaluate("""() => {
              const el = document.querySelector('[data-sb-cart]');
              const panel = el && el.querySelector('.sb-cart__panel');
              const r = panel ? panel.getBoundingClientRect() : null;
              return {
                path: location.pathname + location.search,
                open: !!(el && el.classList.contains('is-open')),
                inView: !!(el && el.classList.contains('is-in')),
                panelW: r ? Math.round(r.width) : null,
                panelX: r ? Math.round(r.left) : null,
                text: el ? (el.innerText || '').replace(/\s+/g, ' ').slice(0, 90) : ''
              };
            }""")
            got = "page" if d["path"].startswith("/cart") else (
                "drawer" if d["open"] else "neither")
            flag = "OK " if got == want else "FAIL"
            if got != want:
                ok = False
            print("\n%s %-13s %dx%-5d want %-6s got %s"
                  % (flag, name, w, h, want, got))
            print("      landed on   : %s" % d["path"][:52])
            print("      bag in page : %s" % has_bag)
            if d["panelW"]:
                print("      drawer panel: %dpx wide at x=%d" % (d["panelW"], d["panelX"]))
                print("      says        : %s" % d["text"])
            shot = os.path.join(SHOTS, "after-add-%s.png" % name)
            pg.screenshot(path=shot)
            print("      shot        : %s" % os.path.relpath(shot, HERE))
            ctx.close()
        b.close()
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
