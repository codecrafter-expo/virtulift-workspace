# -*- coding: utf-8 -*-
"""Does a desktop read the way the phone does?

    python tools/verify_hero_parity.py

The owner's ask, 2026-10-22: the right column on a desktop should carry the same block
the phone shows under the gallery - review line, eyebrow, name, subhead, promise,
benefits - and not the theme's own brand / title / price / rating row, which the phone
has always hidden. Exactly ONE copy of the hero may be on screen at any width.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots", "parity")
U = ("https://celestelamour.com/products/"
     "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1")
THEME_FOUR = [".pdp-block-brand", ".pdp-block-title-wrap",
              ".pdp-block-price", ".pdp-rating-promo-row"]
HERO_PARTS = [".clx-sq-stars-row", ".clx-sq-eyebrow", ".clx-sq-title",
              ".clx-sq-subhead", ".clx-sq-promise", ".clx-sq-benefits"]
JS = """(sels) => {
  const vis = e => { if (!e) return false;
    const r = e.getBoundingClientRect(); const c = getComputedStyle(e);
    return c.display !== 'none' && (r.width > 0 || r.height > 0); };
  const o = {heroCopies: 0, where: null, parts: {}, theme: {}};
  document.querySelectorAll('.clx-hero-at').forEach(w => {
    if (vis(w) && vis(w.querySelector('.clx-sq-hero'))) {
      o.heroCopies++;
      o.where = w.classList.contains('clx-hero-at--info') ? 'RIGHT' : 'under gallery';
    }
  });
  sels.hero.forEach(s => {
    o.parts[s] = Array.from(document.querySelectorAll(s)).filter(vis).length; });
  sels.theme.forEach(s => {
    o.theme[s] = Array.from(document.querySelectorAll(s)).filter(vis).length; });
  return o;
}"""


def main():
    os.makedirs(SHOTS, exist_ok=True)
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        for label, w, h, mob in [("mobile-390", 390, 844, True),
                                 ("tablet-768", 768, 1024, False),
                                 ("desktop-1024", 1024, 1200, False),
                                 ("desktop-1440", 1440, 900, False)]:
            ctx = b.new_context(viewport={"width": w, "height": h},
                                is_mobile=mob, has_touch=mob)
            pg = ctx.new_page()
            # the storefront occasionally stalls a first load; a timeout here is the
            # network, not a verdict on the page, so retry rather than report a failure
            for attempt in range(3):
                try:
                    pg.goto(U, wait_until="domcontentloaded", timeout=90000)
                    pg.wait_for_selector("[data-clx-pair]", state="attached",
                                         timeout=45000)
                    break
                except Exception:
                    if attempt == 2:
                        raise SystemExit("%s: the page would not load three times"
                                         % label)
                    print("      (slow load, retrying)")
            pg.wait_for_timeout(3500)
            d = pg.evaluate(JS, {"hero": HERO_PARTS, "theme": THEME_FOUR})

            want_where = "RIGHT" if w >= 1024 else "under gallery"
            missing = [s for s, n in d["parts"].items() if n != 1]
            leftover = [s for s, n in d["theme"].items() if n != 0]
            good = (d["heroCopies"] == 1 and d["where"] == want_where
                    and not missing and not leftover)
            if not good:
                ok = False
            print("\n%s %-13s %dx%d" % ("OK  " if good else "FAIL", label, w, h))
            print("      hero copies on screen : %d (want 1)" % d["heroCopies"])
            print("      hero sits             : %s (want %s)"
                  % (d["where"], want_where))
            print("      all six parts shown   : %s"
                  % ("yes" if not missing else "NO - " + ", ".join(missing)))
            print("      theme's four hidden   : %s"
                  % ("yes" if not leftover else "NO - " + ", ".join(leftover)))
            # the name must be ONE size: the accent half is a span the info panel
            # was shrinking to 14px while the h1 sat at 28
            t = pg.evaluate("""() => {
              const vis = e => { if (!e) return false;
                const r = e.getBoundingClientRect(); const c = getComputedStyle(e);
                return c.display !== 'none' && (r.width > 0 || r.height > 0); };
              const host = Array.from(document.querySelectorAll('.clx-hero-at'))
                             .find(vis);
              const h1 = host && host.querySelector('.clx-sq-title');
              const sp = h1 && h1.querySelector('.clx-sq-t2');
              if (!h1) return null;
              return [getComputedStyle(h1).fontSize,
                      sp ? getComputedStyle(sp).fontSize : getComputedStyle(h1).fontSize];
            }""")
            same = bool(t) and t[0] == t[1]
            if not same:
                good = False
                ok = False
            print("      name is one size      : %s"
                  % ("yes (%s)" % t[0] if same else "NO - h1 %s, accent %s"
                     % (t[0], t[1])))
            # nothing in the block may run past the column it sits in
            over = pg.evaluate("""() => {
              const vis = e => { if (!e) return false;
                const r = e.getBoundingClientRect(); const c = getComputedStyle(e);
                return c.display !== 'none' && (r.width > 0 || r.height > 0); };
              const host = Array.from(document.querySelectorAll('.clx-hero-at'))
                             .find(vis);
              if (!host) return [];
              const lim = host.getBoundingClientRect().right + 1;
              return Array.from(host.querySelectorAll('*'))
                .filter(e => e.getBoundingClientRect().right > lim)
                .map(e => (e.className||'').toString().slice(0, 30)).slice(0, 5);
            }""")
            if over:
                good = False
                ok = False
            print("      nothing overflows     : %s"
                  % ("yes" if not over else "NO - " + ", ".join(over)))
            shot = os.path.join(SHOTS, "%s.png" % label)
            pg.screenshot(path=shot)
            ctx.close()
        b.close()
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
