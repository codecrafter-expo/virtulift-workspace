"""
Supplement listing teardown — Amazon ASIN + Shopify DTC + TikTok Shop.

Reusable competitive-analysis harness. Point it at a set of ASINs and brand
domains and it returns the three things that actually decide a category:
  1. sales velocity  (Amazon "bought in past month" x price = monthly gross)
  2. unit economics  ($ per 100mg elemental — strips out the label games)
  3. channel gaps    (who is winning on Amazon but absent from TikTok Shop)

USAGE
  Step 1 (Amazon): the ASIN scrape must run inside a real browser session.
      Amazon 503s server-side fetches. Open amazon.com in the Browser pane,
      then paste AMAZON_JS (below) into the javascript console / the
      mcp__Claude_Browser__javascript_tool. Same-origin fetch carries your
      cookies, so it returns 200. Save the JSON to amazon.json.
  Step 2 (Shopify + math):
      python teardown.py

Windows note: use `python`, not `python3` (Store alias stub exits 0 silently).
"""

import json
import os
import re
import subprocess
import sys

# --------------------------------------------------------------------------
# CONFIG — edit these two blocks to retarget the analysis at any category
# --------------------------------------------------------------------------

# elemental_mg_per_serving x servings_per_bottle = total elemental mg.
# Read these off the Supplement Facts panel, NOT the product title. The title
# almost always quotes compound weight (mag glycinate) not elemental magnesium.
PRODUCTS = {
    "Pure Encapsulations": dict(asin="B07P5K7DQP", price=27.00, elem=120, servings=90,  rank=1),
    "NatureBell":          dict(asin="B0C88BJYX2", price=19.95, elem=90,  servings=240, rank=16),
    "Thorne":              dict(asin="B0F5XYHRPV", price=26.00, elem=None, servings=45, rank=17),
    "BiOptimizers":        dict(asin="B08WPLW4VN", price=39.95, elem=500, servings=30,  rank=18),
    "Double Wood":         dict(asin="B0B6CTYD6S", price=14.49, elem=60,  servings=180, rank=20),
    "Nature Made":         dict(asin="B08XXHCGZT", price=11.20, elem=200, servings=30,  rank=24),
    "Nature's Bounty":     dict(asin="B0DT1JKGPH", price=14.79, elem=240, servings=60,  rank=30),
    "BioEmblem":           dict(asin="B07TNJRN9N", price=20.22, elem=300, servings=30,  rank=33),
}

DOMAINS = [
    "pureencapsulations.com", "naturebellusa.com", "thorne.com", "bioptimizers.com",
    "doublewoodsupplements.com", "naturemade.com", "naturesbounty.com", "bioemblem.com",
]

# Paste into the browser console while on amazon.com. Returns structured JSON
# for every ASIN including the "bought in past month" figure, which is the only
# first-party sales-volume number Amazon publishes.
AMAZON_JS = r"""
(async () => {
  const asins = ["B07P5K7DQP","B0C88BJYX2","B0F5XYHRPV","B08WPLW4VN",
                 "B0B6CTYD6S","B08XXHCGZT","B0DT1JKGPH","B07TNJRN9N"];
  const out = {};
  for (const a of asins) {
    const r = await fetch(`https://www.amazon.com/dp/${a}/?psc=1`, {credentials:'include'});
    const d = new DOMParser().parseFromString(await r.text(), 'text/html');
    const t = s => { const e = d.querySelector(s); return e ? e.textContent.trim().replace(/\s+/g,' ') : null; };
    const body = d.body ? d.body.innerText || d.body.textContent : '';
    out[a] = {
      title: t('#productTitle'),
      brand: t('#bylineInfo'),
      price: t('.a-price .a-offscreen'),
      rating: t('#acrPopover span.a-icon-alt'),
      reviews: t('#acrCustomerReviewText'),
      boughtPastMonth: (body.match(/([\d.,KM+]+)\s*bought in past month/i) || [])[0] || null,
      bsr: ((body.match(/Best Sellers Rank[\s\S]{0,260}/i) || [])[0] || '').replace(/\s+/g,' '),
      aplus: !!d.querySelector('#aplus, #aplus_feature_div, .aplus-module'),
      video: !!d.querySelector('[data-video-url], #main-video-container'),
      bullets: [...d.querySelectorAll('#feature-bullets li span.a-list-item')]
                 .map(e => e.textContent.trim().replace(/\s+/g,' ')).filter(Boolean),
    };
  }
  return out;
})()
"""

# Amazon reports units in buckets ("50K+"), so every figure derived from it is
# a FLOOR, not a point estimate.
BOUGHT = {
    "Pure Encapsulations": 100_000, "NatureBell": 80_000, "Thorne": 80_000,
    "BiOptimizers": 40_000, "Double Wood": 70_000, "Nature Made": 50_000,
    "Nature's Bounty": 80_000, "BioEmblem": 50_000,
}


def unit_economics():
    """$ per 100mg elemental magnesium. The only honest cross-brand comparison."""
    print(f"{'BRAND':<22}{'PRICE':>8}{'ELEM mg':>10}{'$/100mg':>10}{'MO GROSS':>13}{'ANNUALIZED':>13}")
    print("-" * 76)
    rows = []
    for name, p in PRODUCTS.items():
        units = BOUGHT.get(name, 0)
        gross = units * p["price"]
        if p["elem"]:
            total = p["elem"] * p["servings"]
            cost = p["price"] / total * 100
            rows.append((name, p["price"], total, cost, gross))
            print(f"{name:<22}{p['price']:>8.2f}{total:>10,}{cost:>10.3f}"
                  f"{gross:>13,.0f}{gross*12:>13,.0f}")
        else:
            print(f"{name:<22}{p['price']:>8.2f}{'n/d':>10}{'n/d':>10}"
                  f"{gross:>13,.0f}{gross*12:>13,.0f}")
    print("-" * 76)
    tot = sum(BOUGHT.get(n, 0) * p["price"] for n, p in PRODUCTS.items())
    print(f"{'TOTAL (8 ASINs)':<22}{'':>8}{'':>10}{'':>10}{tot:>13,.0f}{tot*12:>13,.0f}")
    if rows:
        rows.sort(key=lambda r: r[3])
        print(f"\nSpread: {rows[0][0]} ${rows[0][3]:.3f}  ->  "
              f"{rows[-1][0]} ${rows[-1][3]:.3f}  = {rows[-1][3]/rows[0][3]:.1f}x")


def detect_platform(domains=DOMAINS):
    """Which DTC sites are Shopify -> which have a readable /products.json."""
    print("\nPLATFORM DETECTION")
    print("-" * 76)
    for d in domains:
        try:
            body = subprocess.run(
                ["curl", "-sL", "--max-time", "15", f"https://{d}"],
                capture_output=True, text=True, errors="ignore").stdout[:200_000]
        except Exception as e:
            print(f"{d:<30} ERROR {e}")
            continue
        plat = ("Shopify" if "cdn.shopify.com" in body else
                "WordPress/Woo" if "wp-content" in body else
                "BigCommerce" if "bigcommerce" in body else "custom")
        print(f"{d:<30} {plat}")


def pull_shopify(domain, keyword="magnesium", limit=250):
    """Any Shopify store leaks its full catalog at /products.json. Free teardown."""
    out = f"{domain.split('.')[0]}.json"
    subprocess.run(["curl", "-sL", "--max-time", "25",
                    f"https://{domain}/products.json?limit={limit}", "-o", out],
                   capture_output=True)
    try:
        data = json.load(open(out, encoding="utf-8"))
    except Exception:
        print(f"  {domain}: products.json blocked or empty (endpoint disabled)")
        return []
    prods = [p for p in data.get("products", [])
             if keyword in (p.get("title", "") + p.get("handle", "")).lower()]
    print(f"\n{domain}: {len(data.get('products', []))} products, "
          f"{len(prods)} matching '{keyword}'")
    for p in prods[:8]:
        prices = [v.get("price") for v in p.get("variants", [])]
        opts = [(o["name"], len(o["values"])) for o in p.get("options", [])]
        body = re.sub("<[^>]+>", " ", p.get("body_html") or "")
        print(f"  {p['title'][:60]:<62} {str(prices[:4]):<28} "
              f"opts={opts} imgs={len(p.get('images', []))} body={len(body)}ch")
    return prods


if __name__ == "__main__":
    unit_economics()
    detect_platform()
    for d in ["bioemblem.com", "naturebellusa.com", "doublewoodsupplements.com"]:
        pull_shopify(d)
