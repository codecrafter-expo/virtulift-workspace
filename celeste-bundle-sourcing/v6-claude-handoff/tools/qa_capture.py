"""Phase 6 - visual and functional acceptance for the V6 offer module.

Renders the V6 template on the UNPUBLISHED V6 theme with Shopify's alternate-template
parameter (?view=square-hero-v6). The same product on the same theme without that
parameter renders the untouched V3 template, which makes the preserved-region comparison
an exact A/B rather than a screenshot guess.

All storefront traffic is tagged CelesteQAbot: celeste_qa_ua tags the store hosts, and
the context user agent carries the same token so every host is covered.
Read-only. Nothing is ever added to a cart and no order is submitted.
"""
import json
import pathlib
import sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "build" / "evidence"
SHOTS = EV / "screens"
SHOTS.mkdir(parents=True, exist_ok=True)

HOST = "https://5k20rb-1r.myshopify.com"
THEME = "146906644531"
PRODUCT = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
VIEW = "square-hero-v6"

IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
DESKTOP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/140.0.0.0 Safari/537.36")

WIDTHS = [
    (360, 780, True), (390, 844, True), (430, 932, True),
    (1280, 1000, False), (1440, 1000, False),
]

# Offer table from the brief: total, leggings pairs, paid pairs, shorts, flares.
EXPECTED = [
    {"total": "$109.99", "pairs": 2, "paid": 1, "shorts": False, "flare": False, "unit": "$54.99 per pair"},
    {"total": "$159", "pairs": 3, "paid": 2, "shorts": True, "flare": False, "unit": "$53.00 per pair"},
    {"total": "$189", "pairs": 4, "paid": 3, "shorts": True, "flare": True, "unit": "$47.25 per pair"},
]

PRESERVED = [
    ("header", "header, .announcement-bar, [data-hl-block='breadcrumb']"),
    ("gallery", ".clx-sq-gallery, .clx-hero-at"),
    ("rating", "[data-hl-block='product_rating']"),
    ("brand", "[data-hl-block='product_brand']"),
    ("title", "[data-hl-block='product_title']"),
    ("colour", "[data-hl-block='color_selector']"),
    ("benefits", ".clx-sq-benefit, [data-hl-block='sq_benefit']"),
]

MEASURE_JS = """
() => {
  const out = {docScrollW: document.documentElement.scrollWidth,
               innerW: window.innerWidth, cards: [], issues: []};
  const cards = [...document.querySelectorAll('.usv6-offer')];
  cards.forEach((c, i) => {
    const q = s => c.querySelector(s);
    const box = el => { if (!el) return null; const r = el.getBoundingClientRect();
      return {l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top),
              b: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height)}; };
    const title = q('.usv6-copy strong'), unit = q('.usv6-unit'),
          total = q('.usv6-total'), badge = q('.usv6-badge'),
          details = q('.usv6-details'), art = q('.usv6-art');
    out.cards.push({
      index: i,
      selected: c.classList.contains('is-selected'),
      ariaPressed: c.getAttribute('aria-pressed'),
      ariaExpanded: c.getAttribute('aria-expanded'),
      detailsHidden: details ? details.hasAttribute('hidden') : null,
      title: title ? title.textContent.trim() : null,
      unitText: unit ? unit.textContent.trim() : null,
      totalText: total ? total.textContent.trim() : null,
      badgeText: badge ? badge.textContent.trim() : null,
      card: box(c), titleBox: box(title), unitBox: box(unit),
      totalBox: box(total), badgeBox: box(badge), artBox: box(art),
      paidImgs: c.querySelectorAll('.usv6-stack--paid img').length,
      freeImgs: c.querySelectorAll('.usv6-stack--free img').length,
      detailRows: [...c.querySelectorAll('.usv6-detail strong')].map(e => e.textContent.trim()),
      hasDivider: !!q('.usv6-divider'),
    });
  });
  const brokenImgs = [...document.querySelectorAll('#usv6 img')]
    .filter(im => !im.complete || im.naturalWidth === 0)
    .map(im => im.getAttribute('src'));
  out.brokenImgs = brokenImgs;
  out.pairs = [...document.querySelectorAll('.usv6-pair')].map(p => ({
    title: p.querySelector('.usv6-pair-title')?.textContent.trim(),
    colour: p.querySelector('strong')?.textContent.trim(),
    free: !!p.querySelector('.usv6-free-tag'),
    active: p.classList.contains('is-active'),
  }));
  out.gifts = [...document.querySelectorAll('.usv6-gift')].map(g => ({
    name: g.querySelector('strong')?.textContent.trim(),
    locked: g.classList.contains('is-locked'),
    status: g.querySelector('.usv6-status')?.textContent.trim(),
  }));
  out.giftSelects = [...document.querySelectorAll('#usv6-gift-fit select')].map(s => ({
    kind: s.getAttribute('data-usv6-giftsize'),
    disabled: s.disabled,
    options: [...s.options].map(o => o.textContent.trim()),
  }));
  out.sizes = [...document.querySelectorAll('.usv6-size-grid button')].map(b => ({
    v: b.textContent.trim(), disabled: b.disabled}));
  out.lengths = [...document.querySelectorAll('.usv6-length-grid button')].map(b => ({
    v: b.textContent.trim(), disabled: b.disabled}));
  out.swatches = [...document.querySelectorAll('.usv6-swatch')].map(b => b.getAttribute('data-usv6-color'));
  out.addText = document.getElementById('usv6-add')?.textContent.trim();
  out.summary = document.getElementById('usv6-summary')?.textContent.trim();
  out.progress = document.getElementById('usv6-progress')?.textContent.trim();
  const root = document.getElementById('usv6');
  out.rootW = root ? Math.round(root.getBoundingClientRect().width) : null;
  out.rootScrollW = root ? root.scrollWidth : null;
  return out;
}
"""

PRESERVED_JS = """
(sel) => {
  const els = [...document.querySelectorAll(sel)];
  return els.map(e => {
    const cs = getComputedStyle(e);
    return {
      text: e.innerText.replace(/\\s+/g, ' ').trim().slice(0, 400),
      font: cs.fontFamily + '|' + cs.fontSize + '|' + cs.fontWeight + '|' + cs.color,
      w: Math.round(e.getBoundingClientRect().width),
    };
  });
}
"""


def open_ctx(browser, w, h, mobile):
    return browser.new_context(
        viewport={"width": w, "height": h},
        device_scale_factor=2 if mobile else 1,
        is_mobile=mobile, has_touch=mobile,
        user_agent=celeste_qa_ua.tag(IPHONE_UA if mobile else DESKTOP_UA),
    )


def load(page, view=None):
    url = f"{HOST}/products/{PRODUCT}" + (f"?view={view}" if view else "")
    page.goto(url, wait_until="domcontentloaded", timeout=120000)
    page.wait_for_timeout(4500)
    return page


def main():
    report = {"theme": THEME, "product_handle": PRODUCT, "view": VIEW, "widths": {}, "problems": []}

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w, h, mobile in WIDTHS:
            ctx = open_ctx(browser, w, h, mobile)
            page = ctx.new_page()
            console = []
            page.on("console", lambda m: console.append(f"{m.type}: {m.text[:160]}") if m.type == "error" else None)

            # pin the unpublished theme for this session
            page.goto(f"{HOST}/?preview_theme_id={THEME}", wait_until="domcontentloaded", timeout=120000)
            theme_id = page.evaluate("window.Shopify && window.Shopify.theme && window.Shopify.theme.id")
            if str(theme_id) != THEME:
                raise SystemExit(f"theme preview did not stick at {w}px (got {theme_id})")

            # ---- V3 baseline (same product, same theme, untouched template) ----
            load(page)
            base = {name: page.evaluate(PRESERVED_JS, sel) for name, sel in PRESERVED}
            page.screenshot(path=str(SHOTS / f"v3-baseline-{w}.png"), full_page=False)

            # ---- V6 template ----
            load(page, VIEW)
            if page.locator("#usv6").count() != 1:
                raise SystemExit(f"offer module did not render at {w}px")
            after = {name: page.evaluate(PRESERVED_JS, sel) for name, sel in PRESERVED}

            preserved_diff = {k: {"v3": base[k], "v6": after[k]} for k in base if base[k] != after[k]}

            width_report = {"theme_id": theme_id, "preserved_diff": preserved_diff,
                            "console_errors": console[:10], "tiers": {}}

            for tier in range(3):
                page.locator(f"[data-usv6-tier='{tier}']").click()
                page.wait_for_timeout(500)
                m = page.evaluate(MEASURE_JS)
                exp = EXPECTED[tier]
                card = m["cards"][tier]

                checks = {
                    "selected_card_is_this_tier": card["selected"] is True,
                    "only_one_expanded": sum(1 for c in m["cards"] if c["detailsHidden"] is False) == 1,
                    "aria_expanded_matches": all(
                        (c["ariaExpanded"] == "true") == (c["detailsHidden"] is False) for c in m["cards"]),
                    "total_matches_table": card["totalText"] == exp["total"],
                    "unit_matches_table": card["unitText"] == exp["unit"],
                    "paid_images_match": card["paidImgs"] == exp["paid"],
                    "pair_tiles_match_table": len(m["pairs"]) == exp["pairs"],
                    "last_pair_marked_free": bool(m["pairs"]) and m["pairs"][-1]["free"] is True,
                    "free_tag_only_on_last": sum(1 for p in m["pairs"] if p["free"]) == 1,
                    "shorts_unlocked": (m["gifts"][1]["locked"] is False) == exp["shorts"],
                    "flare_unlocked": (m["gifts"][2]["locked"] is False) == exp["flare"],
                    "extra_leggings_always_unlocked": m["gifts"][0]["locked"] is False,
                    "gift_selects_match_table": len(m["giftSelects"]) == int(exp["shorts"]) + int(exp["flare"]),
                    "no_broken_images": m["brokenImgs"] == [],
                    "no_horizontal_overflow": m["docScrollW"] <= m["innerW"] + 1,
                    "module_fits_its_column": m["rootScrollW"] <= m["rootW"] + 1,
                }

                # columns and baselines line up across all three cards
                lefts = {c["titleBox"]["l"] for c in m["cards"] if c["titleBox"]}
                unit_lefts = {c["unitBox"]["l"] for c in m["cards"] if c["unitBox"]}
                rights = {c["totalBox"]["r"] for c in m["cards"] if c["totalBox"]}
                art_lefts = {c["artBox"]["l"] for c in m["cards"] if c["artBox"]}
                checks["title_columns_aligned"] = len(lefts) == 1
                checks["unit_columns_aligned"] = len(unit_lefts) == 1
                checks["total_right_edges_aligned"] = len(rights) == 1
                checks["art_columns_aligned"] = len(art_lefts) == 1

                # a selected card must not shift its own text relative to the unselected ones
                sel_title = card["titleBox"]["l"]
                checks["selection_does_not_shift_text"] = all(
                    c["titleBox"]["l"] == sel_title for c in m["cards"] if c["titleBox"])

                # badges sit above the card, never over the title or price
                badge_ok = True
                for c in m["cards"]:
                    if not c["badgeBox"]:
                        continue
                    for other in (c["titleBox"], c["unitBox"], c["totalBox"]):
                        if other and not (c["badgeBox"]["b"] <= other["t"] or c["badgeBox"]["t"] >= other["b"]):
                            if not (c["badgeBox"]["r"] <= other["l"] or c["badgeBox"]["l"] >= other["r"]):
                                badge_ok = False
                checks["badges_clear_of_text"] = badge_ok

                # detail rows match the table
                rows = card["detailRows"]
                expected_rows = []
                if tier == 2:
                    expected_rows.append("3 UltraSculpt leggings pairs")
                expected_rows.append("FREE extra leggings pair")
                if exp["shorts"]:
                    expected_rows.append("FREE black pocket shorts")
                if exp["flare"]:
                    expected_rows.append("FREE black flare leggings")
                checks["detail_rows_match_table"] = rows == expected_rows
                checks["divider_only_on_top_tier"] = card["hasDivider"] == (tier == 2)

                failed = [k for k, v in checks.items() if not v]
                width_report["tiers"][tier] = {
                    "checks": checks, "failed": failed, "measure": m,
                }
                if failed:
                    report["problems"].append({"width": w, "tier": tier, "failed": failed})

                page.locator("#usv6").scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                page.locator("#usv6").screenshot(path=str(SHOTS / f"v6-module-{w}-tier{tier}.png"))

            # keyboard: focus must survive a re-render
            page.locator("[data-usv6-tier='0']").focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(400)
            focused = page.evaluate(
                "() => { const a = document.activeElement;"
                " return a ? (a.getAttribute('data-usv6-tier') || a.className || a.tagName) : null; }")
            width_report["keyboard_focus_after_select"] = focused
            if focused != "0":
                report["problems"].append({"width": w, "tier": "keyboard",
                                           "failed": [f"focus went to {focused!r} instead of the chosen tier"]})

            # back to the default tier, then a full-page shot for the record
            page.locator("[data-usv6-tier='1']").click()
            page.wait_for_timeout(600)
            page.screenshot(path=str(SHOTS / f"v6-fullpage-{w}.png"), full_page=True)

            report["widths"][w] = width_report
            ctx.close()
        browser.close()

    (EV / "qa-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("problems:", len(report["problems"]))
    for p in report["problems"]:
        print("  ", p)
    for w in report["widths"]:
        d = report["widths"][w]["preserved_diff"]
        print(f"  {w}px preserved regions differing from V3 baseline: {sorted(d) or 'none'}")
    print("wrote", EV / "qa-report.json")


if __name__ == "__main__":
    main()
