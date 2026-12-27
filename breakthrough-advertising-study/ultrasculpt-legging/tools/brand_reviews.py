"""Harvest competitor reviews across the high-waisted / tummy-control /
compression legging market.

One brand's reviews cannot ground a Ch. 1 desire analysis -- the question is
what the MARKET wants, not what one seller's customers say. This collects a
multi-brand corpus, and unlike Halara's own feed it keeps the 1-2 star reviews,
which are where the objections (Ch. 10 Redefinition) live.

Platforms and how each was verified (see 03-brand-corpus.md):
  okendo   GET api.okendo.io/v1/stores/<store>/products/shopify-<id>/reviews
  yotpo    GET api-cdn.yotpo.com/v3/storefront/store/<app_key>/product/<id>/reviews
           (api-cdn.yotpo.com/robots.txt allows /v3/storefront/store/*)
  judgeme  reviews are SERVER-RENDERED into the PDP HTML as .jdgm-rev blocks;
           there is no usable public JSON endpoint (api/v1 returns 401)

Discipline, after throttling a free archive earlier in this project:
strictly serial, fixed minimum interval, robots.txt honoured per host,
everything cached to disk, resumable. Budget exploratory requests like paid
ones.

Output:
  data/brands/reviews/<brand>/<product_id>.json   raw per product
  data/brands/corpus.jsonl                        normalized, one review/line
  data/brands/summary.json                        per-brand counts + stars

Usage:
  python brand_reviews.py --dry-run
  python brand_reviews.py --per-brand 8 --pages 3
  python brand_reviews.py --stage corpus
"""
import argparse
import html as htmllib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brand_detect as bd  # noqa: E402  -- reuse its polite get() and robots

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data", "brands")
RAW = os.path.join(OUT, "reviews")
CATALOG = bd.CATALOG

# Verified 2026-10-19. Keys are the PUBLIC widget keys the storefront ships to
# every visitor's browser; none of these are secrets.
BRANDS = {
    "girlfriend": {"platform": "okendo", "label": "Girlfriend Collective",
                   "store": "4cfbaa63-f2fb-40e2-920f-ed2f072cbf53"},
    "setactive":  {"platform": "okendo", "label": "Set Active",
                   "store": "21f4c1ba-7e2f-49ff-93b6-03a6d6616e05"},
    "beyondyoga": {"platform": "yotpo", "label": "Beyond Yoga",
                   "app_key": "zKLdAz8WUNxYGgbSZxk9iD1hAbispWw64AeiGthy"},
    "oneractive": {"platform": "yotpo", "label": "Oner Active",
                   "app_key": "MzMZrptCCIZYigEtdWnNf7rsKPFc6KtFfljAF1gC"},
    "popflex":    {"platform": "yotpo", "label": "POPFLEX",
                   "app_key": "MTu15316ZwVst2CzwcCNBGqZxv2gQaHdneBh8ogm"},
    "crzyoga":    {"platform": "judgeme", "label": "CRZ Yoga"},
    "aybl":       {"platform": "judgeme", "label": "AYBL"},
    "baleaf":     {"platform": "judgeme", "label": "Baleaf"},
    "nvgtn":      {"platform": "judgeme", "label": "NVGTN"},
}

# Rank products by how squarely they sit on this study's promise.
PRIORITY = [
    (re.compile(r"scrunch|butt.?lift|booty", re.I), 5),
    (re.compile(r"tummy|shaping|sculpt|compress|control", re.I), 4),
    (re.compile(r"high.?wais|high.?ris", re.I), 3),
    (re.compile(r"pocket", re.I), 2),
    (re.compile(r"legging|tight", re.I), 1),
]


def score(title):
    return sum(w for rx, w in PRIORITY if rx.search(title or ""))


def load_catalog(brand, limit):
    path = os.path.join(CATALOG, "%s.json" % brand)
    if not os.path.exists(path):
        return []
    prods = json.load(open(path, encoding="utf-8")).get("products") or []
    prods.sort(key=lambda p: score(p.get("title")), reverse=True)
    return prods[:limit]


# --------------------------------------------------------------- per platform
def fetch_okendo(cfg, pid, pages):
    out = []
    for page in range(1, pages + 1):
        url = ("https://api.okendo.io/v1/stores/%s/products/shopify-%s/reviews"
               "?limit=100&page=%d" % (cfg["store"], pid, page))
        st, body = bd.get(url)
        if st != 200:
            break
        try:
            d = json.loads(body)
        except ValueError:
            break
        revs = d.get("reviews") or []
        if not revs:
            break
        out.extend(revs)
        if len(revs) < 100:
            break
    return out


def fetch_yotpo(cfg, pid, pages):
    out = []
    for page in range(1, pages + 1):
        url = ("https://api-cdn.yotpo.com/v3/storefront/store/%s/product/%s/"
               "reviews?perPage=100&page=%d" % (cfg["app_key"], pid, page))
        st, body = bd.get(url)
        if st != 200:
            break
        try:
            d = json.loads(body)
        except ValueError:
            break
        revs = d.get("reviews") or []
        if not revs:
            break
        out.extend(revs)
        if len(revs) < 100:
            break
    return out


# Judge.me emits SINGLE-quoted attributes -- data-score='5', not "5" -- so
# every pattern here is quote-agnostic. Reviews are split on the rating span,
# which opens each one, rather than trying to balance the review div.
JDGM_RATING = re.compile(r"data-score=['\"]([0-9.]+)['\"]")
JDGM_BODY = re.compile(r"jdgm-rev__body['\"]?[^>]*>(.*?)</div>", re.S)
JDGM_TITLE = re.compile(r"jdgm-rev__title['\"]?[^>]*>(.*?)</b>", re.S)
JDGM_AUTHOR = re.compile(r"jdgm-rev__author['\"]?[^>]*>(.*?)</span>", re.S)
JDGM_TIME = re.compile(r"jdgm-rev__timestamp[^>]*data-content=['\"]([^'\"]*)['\"]")


def _strip(s):
    return htmllib.unescape(re.sub(r"<[^>]+>", " ", s or "")).strip()


def fetch_judgeme(cfg, product, pages):
    """Judge.me renders reviews into the PDP HTML. api/v1 returns 401 without a
    private token, so the page itself is the public surface."""
    out = []
    base = product["url"]
    for page in range(1, pages + 1):
        url = base if page == 1 else "%s?jdgm_page=%d" % (base, page)
        st, page_html = bd.get(url)
        if st != 200 or not page_html:
            break
        # Each review opens with its rating span, so that is the split point.
        chunks = page_html.split("jdgm-rev__rating")[1:]
        got = 0
        for ch in chunks:
            ch = ch[:6000]          # a review never runs longer than this
            body = JDGM_BODY.search(ch)
            text = _strip(body.group(1)) if body else ""
            if not text:
                continue
            rating = JDGM_RATING.search(ch[:200])   # the score opens the chunk
            title = JDGM_TITLE.search(ch)
            author = JDGM_AUTHOR.search(ch)
            ts = JDGM_TIME.search(ch)
            out.append({
                "rating": float(rating.group(1)) if rating else None,
                "title": _strip(title.group(1)) if title else None,
                "body": text,
                "author": _strip(author.group(1)) if author else None,
                "date": ts.group(1) if ts else None,
            })
            got += 1
        if got == 0:
            break
    return out


# --------------------------------------------------------------- normalizing
def normalize(brand, cfg, product, raw):
    """Flatten each platform's shape into one schema so the corpus is
    comparable across brands."""
    plat = cfg["platform"]
    recs = []
    for r in raw:
        if plat == "okendo":
            rating = r.get("rating")
            title = r.get("title")
            text = r.get("body")
            author = ((r.get("reviewer") or {}).get("displayName"))
            date = r.get("dateCreated")
        elif plat == "yotpo":
            rating = r.get("score")
            title = r.get("title")
            text = r.get("content")
            author = ((r.get("user") or {}).get("display_name")
                      or r.get("reviewer_display_name"))
            date = r.get("created_at")
        else:  # judgeme
            rating, title, text = r.get("rating"), r.get("title"), r.get("body")
            author, date = r.get("author"), r.get("date")
        text = (text or "").strip()
        if not text:
            continue
        recs.append({
            "brand": brand, "brand_label": cfg["label"], "platform": plat,
            "product_id": product.get("id"), "product": product.get("title"),
            "product_url": product.get("url"),
            "rating": rating, "title": title, "text": text,
            "author": author, "date": date,
        })
    return recs


def harvest_brand(brand, cfg, per_brand, pages, force=False):
    products = load_catalog(brand, per_brand)
    if not products:
        print("%-12s no catalog -- run brand_detect.py first" % brand)
        return 0
    bdir = os.path.join(RAW, brand)
    os.makedirs(bdir, exist_ok=True)
    total = 0
    for p in products:
        path = os.path.join(bdir, "%s.json" % p["id"])
        if os.path.exists(path) and not force:
            total += len(json.load(open(path, encoding="utf-8")).get("raw") or [])
            continue
        if cfg["platform"] == "okendo":
            raw = fetch_okendo(cfg, p["id"], pages)
        elif cfg["platform"] == "yotpo":
            raw = fetch_yotpo(cfg, p["id"], pages)
        else:
            raw = fetch_judgeme(cfg, p, pages)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"brand": brand, "product": p, "count": len(raw),
                       "raw": raw}, f)
        total += len(raw)
        print("  %-10s %-52s %4d" % (brand, (p["title"] or "")[:52], len(raw)))
    return total


def build_corpus():
    recs = []
    if os.path.isdir(RAW):
        for brand in sorted(os.listdir(RAW)):
            cfg = BRANDS.get(brand)
            if not cfg:
                continue
            bdir = os.path.join(RAW, brand)
            for fn in sorted(os.listdir(bdir)):
                blob = json.load(open(os.path.join(bdir, fn), encoding="utf-8"))
                recs.extend(normalize(brand, cfg, blob.get("product") or {},
                                      blob.get("raw") or []))
    seen = set()
    out_path = os.path.join(OUT, "corpus.jsonl")
    summary = {}
    with open(out_path, "w", encoding="utf-8") as out:
        for r in recs:
            k = (r["brand"], r["text"][:160])
            if k in seen:
                continue
            seen.add(k)
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            s = summary.setdefault(r["brand"], {"label": r["brand_label"],
                                                "platform": r["platform"],
                                                "n": 0, "stars": {},
                                                "low_1_2": 0})
            s["n"] += 1
            key = str(r["rating"])
            s["stars"][key] = s["stars"].get(key, 0) + 1
            try:
                if float(r["rating"]) <= 2:
                    s["low_1_2"] += 1
            except (TypeError, ValueError):
                pass
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return out_path, len(seen), summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["harvest", "corpus", "all"], default="all")
    ap.add_argument("--per-brand", type=int, default=8)
    ap.add_argument("--pages", type=int, default=3)
    ap.add_argument("--only", help="comma-separated brand subset")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    brands = dict(BRANDS)
    if args.only:
        want = {b.strip() for b in args.only.split(",")}
        brands = {k: v for k, v in brands.items() if k in want}

    if args.dry_run:
        reqs = len(brands) * args.per_brand * args.pages
        print("brands    : %d" % len(brands))
        for b, c in brands.items():
            print("   %-12s %-9s %d catalog products"
                  % (b, c["platform"], len(load_catalog(b, 999))))
        print("requests  : up to %d (%d brands x %d products x %d pages)"
              % (reqs, len(brands), args.per_brand, args.pages))
        print("interval  : %.1fs serial" % bd.MIN_INTERVAL)
        print("est. time : %.0f min" % (reqs * bd.MIN_INTERVAL / 60))
        print("cost      : $0 -- public review-widget endpoints")
        return 0

    if args.stage in ("harvest", "all"):
        os.makedirs(RAW, exist_ok=True)
        for brand, cfg in brands.items():
            n = harvest_brand(brand, cfg, args.per_brand, args.pages, args.force)
            print("%-12s %-9s total=%d" % (brand, cfg["platform"], n))

    if args.stage in ("corpus", "all"):
        path, n, summary = build_corpus()
        print("\ncorpus: %s (%d reviews)" % (path, n))
        for b, s in sorted(summary.items(), key=lambda kv: -kv[1]["n"]):
            print("  %-22s %-9s %5d reviews  %4d are 1-2 star"
                  % (s["label"], s["platform"], s["n"], s["low_1_2"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
