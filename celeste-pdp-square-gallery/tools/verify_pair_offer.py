# -*- coding: utf-8 -*-
"""Is the offer stated where the colours are chosen, on the live page?

    python tools/verify_pair_offer.py

Checks the strip exists, reads what it SAYS, and confirms it sits ABOVE the instruction
line rather than anywhere else - the whole point of the change is the order of those two.
Shoots a phone-width screenshot of the picker so the result can be looked at, not assumed.
"""
import io, os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401  - every store request goes out as CelesteQAbot
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots")
BASE = "https://celestelamour.com/products/"
PAGES = [("v1", "ultrasculpt-high-waisted-tummy-control-leggings"),
         ("v2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
         ("v3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0")]


def main():
    os.makedirs(SHOTS, exist_ok=True)
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, handle in PAGES:
            ctx = b.new_context(viewport={"width": 390, "height": 844},
                                device_scale_factor=2, is_mobile=True,
                                has_touch=True)
            pg = ctx.new_page()
            pg.goto(BASE + handle + "?no_popup=1", wait_until="domcontentloaded",
                    timeout=90000)
            pg.wait_for_selector("[data-clx-pair]", state="attached", timeout=60000)

            offer = pg.query_selector(".clx-pair__offer")
            prompt = pg.query_selector(".clx-pair__prompt")
            print("\n%s  %s" % (name, BASE + handle))
            if not offer:
                print("  FAIL  no .clx-pair__offer on the page")
                ok = False
            else:
                txt = (offer.inner_text() or "").strip()
                print("  offer strip says   : %r" % txt)
                print("  visible            : %s" % offer.is_visible())
                if not offer.is_visible() or not txt:
                    ok = False
                st = pg.evaluate(
                    "el => { const s = getComputedStyle(el);"
                    " return [s.backgroundColor, s.color, s.textTransform]; }", offer)
                print("  background / text  : %s on %s (%s)" % (st[1], st[0], st[2]))
            if offer and prompt:
                print("  instruction says   : %r" % (prompt.inner_text() or "").strip())
                order = pg.evaluate(
                    "([a, b]) => (a.compareDocumentPosition(b) & 4) ? 'offer first'"
                    " : 'prompt first'", [offer, prompt])
                print("  document order     : %s" % order)
                if order != "offer first":
                    print("  FAIL  the offer has to come first")
                    ok = False
                ay = pg.evaluate("el => el.getBoundingClientRect().top", offer)
                by = pg.evaluate("el => el.getBoundingClientRect().top", prompt)
                print("  on screen          : offer y=%.0f, instruction y=%.0f" % (ay, by))
                if ay >= by:
                    print("  FAIL  the offer is not drawn above the instruction")
                    ok = False

            box = pg.query_selector("[data-clx-pair]")
            if box:
                box.scroll_into_view_if_needed()
                pg.wait_for_timeout(400)
                shot = os.path.join(SHOTS, "pair-offer-%s.png" % name)
                box.screenshot(path=shot)
                print("  shot               : %s" % os.path.relpath(shot, HERE))
            ctx.close()
        b.close()
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
