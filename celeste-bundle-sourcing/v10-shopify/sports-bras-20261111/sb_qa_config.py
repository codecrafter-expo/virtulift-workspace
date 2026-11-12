# -*- coding: utf-8 -*-
"""Live verification that needs NO cart write.

Cart adds are being refused with 429, so totals cannot be proved live right now. What can
still be proved is that the deployed cart is wired correctly: the bra catalog it renders,
the protection settings it will apply, and the exact customer-facing copy. Read from the
live page, not from the package.
"""
import json
import sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")

PROBE = """() => {
  const theme = window.Shopify && window.Shopify.theme;
  const node = document.querySelector('[data-sb-cart-config]');
  let cfg = null;
  try { cfg = node ? JSON.parse(node.textContent) : null; } catch (e) { cfg = 'PARSE_FAIL'; }
  const bra = cfg && cfg.upsell && cfg.upsell.braPack;
  const prot = cfg && (cfg.protection || (cfg.upsell && cfg.upsell.protection));
  return {
    themeId: theme && theme.id,
    role: theme && theme.role,
    configFound: !!node,
    braPacks: bra ? bra.packs.length : null,
    braVariants: bra ? bra.packs.reduce((n, p) => n + p.variants.length, 0) : null,
    braProductIds: bra ? [...new Set(bra.packs.map(p => String(p.productId
                      || (p.variants[0] && p.variants[0].productId) || '')))] : null,
    braSizes: bra ? [...new Set(bra.packs.flatMap(
                   p => p.variants.map(v => v.size)))].sort() : null,
    braPrice: bra ? (bra.price || bra.priceCents || null) : null,
    braCompare: bra ? (bra.compareAt || bra.compareAtCents || null) : null,
    protection: prot ? {
      variantId: prot.variantId || prot.variant_id,
      productId: prot.productId || prot.product_id,
      cents: prot.cents || prot.priceCents || prot.price,
      defaultOn: prot.defaultOn !== undefined ? prot.defaultOn : prot.default_on,
      title: prot.title, description: prot.description
    } : null,
    trackerLive: !!window.CelesteLastProduct
  };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_context(viewport={"width": 393, "height": 852},
                               is_mobile=True, has_touch=True).new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(4000)
    out = page.evaluate(PROBE)
    print(json.dumps(out, indent=1))
    assert str(out["themeId"]) == "146022301747", out
    assert out["role"] == "main", out
    checks = {
        "config rendered": out["configFound"],
        "13 supplier packs": out["braPacks"] == 13,
        "52 exact variants": out["braVariants"] == 52,
        "sizes S/M/L/XL only": out["braSizes"] == ["L", "M", "S", "XL"],
        "protection variant 45331661324339":
            str((out["protection"] or {}).get("variantId")) == "45331661324339",
        "protection default ON": (out["protection"] or {}).get("defaultOn") is True,
        "tracker live": out["trackerLive"],
    }
    print()
    for k, v in checks.items():
        print("  %-36s %s" % (k, "OK" if v else "*** CHECK ***"))
    with open("sbqa-config.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"probe": out, "checks": checks}, indent=2) + "\n")
    page.screenshot(path="sbqa-config.png")
    browser.close()
