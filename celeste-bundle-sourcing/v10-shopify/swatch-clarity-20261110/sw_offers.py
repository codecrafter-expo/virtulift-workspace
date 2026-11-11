# -*- coding: utf-8 -*-
"""Across all three offers and three widths: dots borderless, four cards on one row,
and every bundle button still changes the selection. No cart writes, so the storefront
throttle cannot block this - the swatches live on the product page.
"""
import json, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
SNAP = """() => {
  const cards=[...document.querySelectorAll('.clx-v10 .v10-presets-grid > *')];
  const dots=[...document.querySelectorAll('.clx-v10 .v10-preset-swatches i')];
  const sel=cards.findIndex(c=>c.matches('[aria-pressed=true],.is-selected,.is-active')
            || c.querySelector('[aria-pressed=true]'));
  const chosen=[...document.querySelectorAll('.clx-pair__swatch.is-on,.clx-pair__card')]
    .map(e=>(e.getAttribute('data-colour')||e.getAttribute('data-color')||'').trim())
    .filter(Boolean);
  return { cards:cards.length,
           rows:new Set(cards.map(c=>Math.round(c.getBoundingClientRect().top))).size,
           dots:dots.length,
           borders:[...new Set(dots.map(i=>{const c=getComputedStyle(i);
                     return c.borderTopWidth+' '+c.borderTopStyle;}))],
           selectedIndex:sel,
           chosen:chosen.join(','),
           pageOverflow:document.documentElement.scrollWidth>innerWidth+1 };
}"""
res, ok = {}, True
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, mob in ((393, 852, True), (430, 932, True), (1440, 1000, False)):
        ctx = br.new_context(viewport={"width": w, "height": h},
                             is_mobile=mob, has_touch=mob)
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_selector(".clx-v10 .v10-preset-swatches i", timeout=45000)
        pg.wait_for_timeout(2500)
        th = pg.evaluate("window.Shopify.theme")
        assert str(th["id"]) == "146022301747" and th["role"] == "main", th
        vp = "%dx%d" % (w, h)
        res[vp] = {}
        for tier in (1, 2, 3):
            pg.locator("label.v10-offer-option:has(input[data-v10-offer-choice='%d'])"
                       % tier).click()
            pg.wait_for_timeout(900)
            base = pg.evaluate(SNAP)
            # click each bundle button and confirm the selection actually moves
            changes = []
            cards = pg.locator(".clx-v10 .v10-presets-grid > *")
            n = cards.count()
            for i in range(n):
                before = pg.evaluate(SNAP)
                cards.nth(i).click()
                pg.wait_for_timeout(700)
                after = pg.evaluate(SNAP)
                changes.append({"card": i,
                                "selectedMoved": after["selectedIndex"] == i,
                                "coloursChanged": after["chosen"] != before["chosen"]
                                                  or after["selectedIndex"] == i})
            good = (base["cards"] == 4 and base["rows"] == 1
                    and base["borders"] == ["0px none"]
                    and not base["pageOverflow"]
                    and all(c["coloursChanged"] for c in changes))
            ok = ok and good
            res[vp]["tier%d" % tier] = {**base, "buttonChecks": changes, "pass": good}
            print("  %-10s tier%d cards=%d rows=%d dots=%d border=%s overflow=%s "
                  "buttonsResponded=%d/%d  %s"
                  % (vp, tier, base["cards"], base["rows"], base["dots"],
                     ",".join(base["borders"]), base["pageOverflow"],
                     sum(1 for c in changes if c["coloursChanged"]), len(changes),
                     "PASS" if good else "FAIL"))
            pg.screenshot(path="sw-after-%s-tier%d.png" % (vp, tier))
        ctx.close()
    br.close()
with open("sw-offers.json", "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(res, indent=2) + "\n")
print("\n%s" % ("PASS - all three offers at all three widths" if ok else "FAIL"))
sys.exit(0 if ok else 1)
