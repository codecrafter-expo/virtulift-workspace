"""Detect the review platform and public widget key for each competitor brand.

Leaders in the high-waisted / tummy-control / compression legging space. The
point is a desire-and-objection corpus wider than one brand, because Ch. 1
asks what the MARKET wants, not what one seller's customers say.

Reuses the approach proven in
Gym Shark/review-photo-reference/collect.py: robots.txt honoured per host,
strictly serial, fixed minimum interval, everything cached to disk.

Two requests per brand, at most:
  1. /products.json      -- Shopify brands expose id + handle + title in one
                            call, which is exactly what the Okendo and Yotpo
                            review APIs need. Non-Shopify brands 404 here.
  2. one PDP's HTML      -- scanned for the review platform's signature and
                            its PUBLIC widget key (the same key the page ships
                            to every visitor's browser).

Output:
  data/brands/catalog/<brand>.json    matching products
  data/brands/platforms.json          brand -> platform + key + evidence

Nothing is harvested here. This only works out who uses what.

Usage:
  python brand_detect.py --dry-run
  python brand_detect.py
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data", "brands")
CATALOG = os.path.join(OUT, "catalog")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}
MIN_INTERVAL = 2.5          # seconds between ANY two requests, never parallel
_LAST = {"t": 0.0}

# Leaders in this space. "shopify" marks brands whose /products.json should
# work; the rest are enterprise stacks (usually Bazaarvoice) where a PDP URL
# has to be given directly.
BRANDS = {
    # --- direct competitors on the exact promise (scrunch / lift / shaping)
    "nvgtn":        {"origin": "https://nvgtn.com", "shopify": True},
    "oneractive":   {"origin": "https://oneractive.com", "shopify": True},
    "bombshell":    {"origin": "https://www.bombshellsportswear.com", "shopify": True},
    "aybl":         {"origin": "https://aybl.com", "shopify": True},
    "popflex":      {"origin": "https://popflexactive.com", "shopify": True},

    # --- tummy-control / compression authorities
    "spanx":        {"origin": "https://spanx.com", "shopify": True},
    "girlfriend":   {"origin": "https://girlfriend.com", "shopify": True},
    "beyondyoga":   {"origin": "https://beyondyoga.com", "shopify": True},
    "crzyoga":      {"origin": "https://www.crzyoga.com", "shopify": True},
    "baleaf":       {"origin": "https://www.baleaf.com", "shopify": True},
    "setactive":    {"origin": "https://setactive.co", "shopify": True},

    # --- mass-market leaders, enterprise review stacks
    "athleta":      {"origin": "https://athleta.gap.com", "shopify": False,
                     "pdp": "https://athleta.gap.com/browse/product.do?pid=511773"},
    "aerie":        {"origin": "https://www.ae.com", "shopify": False,
                     "pdp": "https://www.ae.com/us/en/p/aerie/leggings/offline-real-me-leggings/offline-real-me-high-waisted-legging/0730_5786_001"},
    "fabletics":    {"origin": "https://www.fabletics.com", "shopify": False,
                     "pdp": "https://www.fabletics.com/products/powerhold-high-waisted-legging"},
    "alo":          {"origin": "https://www.aloyoga.com", "shopify": True},
}

# Words that mark a product as in-scope for this study.
WANT = re.compile(
    r"legging|tight|yoga pant|biker short|shaping|sculpt|compress|tummy|"
    r"high.?wais|high.?ris|scrunch", re.I)
SKIP = re.compile(r"\bbra\b|top|tank|jacket|hoodie|sock|bag|bottle|gift ?card", re.I)

# Review platform signatures. Each entry: (platform, regexes that prove it,
# regexes that capture the public key).
SIGNATURES = [
    ("bazaarvoice",
     [r"bazaarvoice\.com", r"bvapi", r"apiversion=5\.4"],
     [r'passkey["\']?\s*[:=]\s*["\']([A-Za-z0-9]{20,})["\']',
      r'passkey=([A-Za-z0-9]{20,})']),
    ("yotpo",
     [r"yotpo\.com", r"yotpo-widget", r"staticw2\.yotpo"],
     [r'appKey["\']?\s*[:=]\s*["\']([A-Za-z0-9]{20,})["\']',
      r'app_key["\']?\s*[:=]\s*["\']([A-Za-z0-9]{20,})["\']',
      r'yotpo\.com/v\d/storefront/store/([A-Za-z0-9]{20,})']),
    ("okendo",
     [r"okendo\.io", r"oke-reviews", r"okendoStore"],
     [r'subscriberId["\']?\s*[:=]\s*["\']([0-9a-f-]{30,})["\']',
      r'okendo\.io/v\d/stores/([0-9a-f-]{30,})',
      r'data-oke-store-id=["\']([0-9a-f-]{30,})["\']']),
    ("judgeme",
     [r"judge\.me", r"jdgm-"],
     [r'shop_domain["\']?\s*[:=]\s*["\']([a-z0-9.\-]+)["\']']),
    ("loox",
     [r"loox\.io", r"looxReviews"],
     [r'loox\.io/widget/([A-Za-z0-9_\-]+)']),
    ("stamped",
     [r"stamped\.io", r"stamped-reviews"],
     [r'apiKey["\']?\s*[:=]\s*["\']([A-Za-z0-9\-]{20,})["\']']),
    ("junip",
     [r"junip\.co", r"junip-store-key"],
     [r'junip-store-key["\']?\s*[:=]\s*["\']([A-Za-z0-9_\-]+)["\']']),
    ("reviewsio",
     [r"reviews\.io", r"reviewsio-"],
     [r'store["\']?\s*[:=]\s*["\']([A-Za-z0-9.\-]+)["\']']),
    ("powerreviews",
     [r"powerreviews\.com"],
     [r'apiKey["\']?\s*[:=]\s*["\']([A-Za-z0-9\-]{20,})["\']']),
    ("shopify_native",
     [r"shopify-product-reviews", r"spr-badge"],
     []),
]

_ROBOTS = {}


def pause():
    dt = time.monotonic() - _LAST["t"]
    if dt < MIN_INTERVAL:
        time.sleep(MIN_INTERVAL - dt)


def get(url, timeout=45):
    """Serial GET with a hard floor on interval. Returns (status, text)."""
    pause()
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return -1, str(e)[:120]
    finally:
        _LAST["t"] = time.monotonic()


def robots_allows(origin, path):
    """Honour robots.txt. RFC 9309: a 4xx means no restrictions; a 5xx means
    assume disallow."""
    if origin not in _ROBOTS:
        status, text = get(origin.rstrip("/") + "/robots.txt")
        if 200 <= status < 300:
            rules, agent_all = [], False
            for line in text.splitlines():
                line = line.split("#")[0].strip()
                if not line:
                    continue
                k, _, v = line.partition(":")
                k, v = k.strip().lower(), v.strip()
                if k == "user-agent":
                    agent_all = (v == "*")
                elif k == "disallow" and agent_all and v:
                    rules.append(v)
            _ROBOTS[origin] = rules
        elif 400 <= status < 500:
            _ROBOTS[origin] = []
        else:
            _ROBOTS[origin] = None
    rules = _ROBOTS[origin]
    if rules is None:
        return False
    return not any(path.startswith(r) for r in rules)


def shopify_catalog(brand, cfg):
    """One request gets id + handle + title for up to 250 products."""
    origin = cfg["origin"].rstrip("/")
    if not robots_allows(origin, "/products.json"):
        return None, "robots.txt disallows /products.json"
    status, text = get(origin + "/products.json?limit=250")
    if status != 200 or not text.strip().startswith("{"):
        return None, "HTTP %s" % status
    try:
        products = json.loads(text).get("products") or []
    except ValueError:
        return None, "unparseable json"
    hits = []
    for p in products:
        title = p.get("title") or ""
        if SKIP.search(title) or not WANT.search(title):
            continue
        hits.append({"id": p.get("id"), "handle": p.get("handle"),
                     "title": title,
                     "url": "%s/products/%s" % (origin, p.get("handle"))})
    os.makedirs(CATALOG, exist_ok=True)
    with open(os.path.join(CATALOG, "%s.json" % brand), "w", encoding="utf-8") as f:
        json.dump({"brand": brand, "origin": origin,
                   "total_products": len(products), "matched": len(hits),
                   "products": hits}, f, indent=1)
    return hits, None


def detect_platform(url):
    status, html = get(url)
    if status != 200 or not html:
        return {"ok": False, "reason": "HTTP %s" % status}
    found = []
    for platform, proofs, keypats in SIGNATURES:
        if not any(re.search(p, html, re.I) for p in proofs):
            continue
        key = None
        for kp in keypats:
            m = re.search(kp, html)
            if m:
                key = m.group(1)
                break
        found.append({"platform": platform, "key": key})
    return {"ok": True, "status": status, "html_len": len(html),
            "platforms": found}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="comma-separated brand subset")
    args = ap.parse_args()

    brands = dict(BRANDS)
    if args.only:
        want = {b.strip() for b in args.only.split(",")}
        brands = {k: v for k, v in brands.items() if k in want}

    if args.dry_run:
        n_shop = sum(1 for c in brands.values() if c.get("shopify"))
        print("brands        : %d (%d shopify, %d enterprise)"
              % (len(brands), n_shop, len(brands) - n_shop))
        print("requests      : up to %d (robots + catalog + one PDP each)"
              % (len(brands) * 3))
        print("min interval  : %.1fs, strictly serial" % MIN_INTERVAL)
        print("est. time     : %.0f min" % (len(brands) * 3 * MIN_INTERVAL / 60))
        print("cost          : $0 -- public storefront endpoints only")
        return 0

    os.makedirs(OUT, exist_ok=True)
    results = {}
    for brand, cfg in brands.items():
        entry = {"origin": cfg["origin"], "shopify": bool(cfg.get("shopify"))}
        pdp = cfg.get("pdp")
        if cfg.get("shopify"):
            hits, err = shopify_catalog(brand, cfg)
            if err:
                entry["catalog_error"] = err
            else:
                entry["matched_products"] = len(hits)
                if hits:
                    entry["sample"] = [h["title"] for h in hits[:3]]
                    pdp = hits[0]["url"]
        if pdp:
            entry["pdp"] = pdp
            entry["detect"] = detect_platform(pdp)
        results[brand] = entry
        plats = ", ".join(
            "%s(%s)" % (p["platform"], "key" if p["key"] else "no key")
            for p in (entry.get("detect", {}).get("platforms") or [])) or "-"
        print("%-12s products=%-4s platforms=%s"
              % (brand, entry.get("matched_products", "n/a"), plats))

    with open(os.path.join(OUT, "platforms.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    print("\nwrote %s" % os.path.join(OUT, "platforms.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
