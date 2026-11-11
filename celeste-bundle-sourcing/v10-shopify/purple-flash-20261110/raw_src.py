# -*- coding: utf-8 -*-
"""Read the RAW HTML Shopify sends, before any script runs, for V10 and for V3 (covered)."""
import re, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URLS = {
    "V10 (uncovered)": "https://celestelamour.com/products/"
                       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0",
    "V3  (covered)":   "https://celestelamour.com/products/"
                       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0",
}
with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                         has_touch=True)
    for label, url in URLS.items():
        pg = ctx.new_page()
        r = pg.goto(url, wait_until="commit", timeout=90000)
        raw = r.text()
        pg.close()
        print("\n%s  HTTP %s  %d bytes of HTML" % (label, r.status, len(raw)))
        checks = {
            "<style id=hl-first-paint>": 'id="hl-first-paint"' in raw,
            "header-group markup":       "shopify-section-group-header-group" in raw,
            "lavender #F4F1F8":          "#F4F1F8" in raw or "#f4f1f8" in raw,
            "theme announcement bar":    "announcement-bar" in raw,
            "hl-hdr custom header":      "hl-hdr" in raw,
        }
        for k, v in checks.items():
            print("   %-28s %s" % (k, v))
        m = re.search(r"<body[^>]*>", raw)
        print("   %-28s %s" % ("<body> tag", (m.group(0)[:110] if m else "?")))
    br.close()
