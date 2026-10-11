"""Dev-theme preview (cookie-pinned) - what rating/review markup the two pack pages actually serve.
Plus the store's real lifetime order count, for the comparison."""
import http.cookiejar, json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
DEV = 146164154419
PAGES = {
    "pk_dev": "https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV,
    "pkp_dev": "https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV,
}
res = {}
for name, url in PAGES.items():
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", UA), ("Accept", "text/html")]
    html = op.open(url, timeout=90).read().decode("utf-8", "replace")
    if "preview_theme_id" in url:  # second hit now carries the pinned cookie
        html = op.open(url, timeout=90).read().decode("utf-8", "replace")
    flat = re.sub(r"\s+", " ", html)
    tid = re.search(r'Shopify\.theme\s*=\s*\{\s*"id":(\d+),"name":"([^"]*)","role":"([^"]*)"', flat)
    blocks = []
    for m in re.finditer(r'<(?:div|span)[^>]*class="[^"]*pdp-rating-inline[^"]*"[^>]*>.{0,400}?</div>', flat):
        blocks.append(m.group(0))
    res[name] = {
        "url": url, "bytes": len(html),
        "theme_id": tid.group(1) if tid else None,
        "theme_name": tid.group(2) if tid else None,
        "theme_role": tid.group(3) if tid else None,
        "rating_blocks": blocks[:4],
        "rating_value_rendered": sorted(set(re.findall(r'class="pdp-rating-value">([^<]+)<', flat))),
        "review_count_rendered": sorted(set(re.findall(r'class="pdp-review-count"[^>]*>\(([^)]+)\)', flat))),
        "json_ld_agg": re.findall(r'"aggregateRating"\s*:\s*\{[^}]{0,220}\}', flat)[:3],
        "celeste_reviews_section": "celeste-reviews" in flat,
    }
    print("==", name, "theme", res[name]["theme_id"], res[name]["theme_role"], res[name]["theme_name"])
    print("   rating value :", res[name]["rating_value_rendered"])
    print("   review count :", res[name]["review_count_rendered"])
    print("   json-ld agg  :", res[name]["json_ld_agg"])
    for b in res[name]["rating_blocks"][:2]:
        print("   block:", b[:300])

q = """query{ ordersCount(limit:100000){ count precision } shop{ name myshopifyDomain } }"""
try:
    o = gql(q)
    res["_orders"] = o
    print("\nlifetime orders:", o["ordersCount"], "| shop", o["shop"]["myshopifyDomain"])
except Exception as e:
    res["_orders"] = {"error": str(e)[:200]}
    print("\norder count query failed:", str(e)[:160])

with open(os.path.join(OUT, "probe_dev_reviews.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_dev_reviews.json")
