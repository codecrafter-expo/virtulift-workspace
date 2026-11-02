"""Phase 6 - does the preserved colour selector still drive the gallery?

A/B on one product and one unpublished theme: the untouched V3 template versus the V6
template, at mobile and desktop. Each side clicks the same preserved colour control and
records the active hero image and the selected-colour label before and after.

This is the authoritative evidence for "preserve the source colour-to-gallery behaviour".
The same check inside qa_behaviour.py runs after a long module interaction, where the
storefront's own marketing pop-up can intercept the page; this one runs on a fresh load.

Tagged CelesteQAbot. Read-only.
"""
import json
import pathlib
import sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "build" / "evidence"
HOST = "https://5k20rb-1r.myshopify.com"
THEME = "146906644531"
PRODUCT = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"

DESKTOP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/140.0.0.0 Safari/537.36")
IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")

SNAP = """() => ({
  hero: (() => { const i = document.querySelector(
      '.pdp-media-item.cl-active img, .pdp-media-item.is-visible img');
      return i ? (i.currentSrc || i.src) : null; })(),
  firstBig: (() => { const i = [...document.querySelectorAll('img')]
      .find(x => x.getBoundingClientRect().width > 200);
      return i ? (i.currentSrc || i.src) : null; })(),
  label: (document.querySelector('.pdp-selected-color-label') || {}).textContent,
  qtyBreakHosts: document.querySelectorAll('.clx-qb-host').length,
  oldPairChooser: document.querySelectorAll('.clx-alo__chosen').length
})"""

CLICK = """(c) => { const e = [...document.querySelectorAll('[data-option-value="' + c + '"]')];
  e.forEach(x => x.click()); return e.length; }"""


def main():
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for name, (w, h, mob, ua) in {
            "mobile-390": (390, 844, True, IPHONE_UA),
            "desktop-1440": (1440, 1000, False, DESKTOP_UA),
        }.items():
            ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob,
                                user_agent=celeste_qa_ua.tag(ua))
            page = ctx.new_page()
            page.goto(f"{HOST}/?preview_theme_id={THEME}", wait_until="domcontentloaded", timeout=120000)
            for label, view in (("v3_template", ""), ("v6_template", "?view=square-hero-v6")):
                page.goto(f"{HOST}/products/{PRODUCT}{view}", wait_until="domcontentloaded", timeout=120000)
                page.wait_for_timeout(5000)
                before = page.evaluate(SNAP)
                clicked = page.evaluate(CLICK, "Volcanic Ash")
                page.wait_for_timeout(2500)
                after = page.evaluate(SNAP)
                out[f"{name}/{label}"] = {
                    "clicked_controls": clicked,
                    "before": before, "after": after,
                    "hero_changed": before["hero"] != after["hero"],
                    "label_changed": before["label"] != after["label"],
                }
            ctx.close()
        b.close()

    (EV / "colour-gallery-ab.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for k, v in out.items():
        print(f"{k:28} hero_changed={v['hero_changed']} label_changed={v['label_changed']} "
              f"label={v['after']['label']!r} qty_break_hosts={v['after']['qtyBreakHosts']} "
              f"old_pair_chooser={v['after']['oldPairChooser']}")
    v3m, v6m = out["mobile-390/v3_template"], out["mobile-390/v6_template"]
    v3d, v6d = out["desktop-1440/v3_template"], out["desktop-1440/v6_template"]
    same = (v3m["hero_changed"] == v6m["hero_changed"] and v3d["hero_changed"] == v6d["hero_changed"]
            and v3m["label_changed"] == v6m["label_changed"] and v3d["label_changed"] == v6d["label_changed"])
    print("colour-to-gallery behaviour identical in V3 and V6:", same)


if __name__ == "__main__":
    main()
