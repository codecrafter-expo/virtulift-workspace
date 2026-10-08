#!/usr/bin/env python3
"""status.py -- one-glance pipeline status.

  python status.py            # offline: scraped collections table + overall + build state
  python status.py --store    # also query the live Shopify store (collections + product counts)
  python status.py --new      # which config/collections.txt handles are NEW vs already scraped

Dedup facts this reflects:
  * A collection is "already scraped" if data/collection-<handle>.json exists.
  * A product is "already scraped" if data/raw/<slug>/next_data.json exists -- so a slug
    that appears in several collections is scraped ONCE (never twice).
"""
import sys
import re
import halara_common as hc

try:
    from scrape_products import _safe
except Exception:
    def _safe(name, maxlen=120):
        return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(name)).strip()[:maxlen] or "unknown"


def collection_files():
    return sorted(hc.DATA.glob("collection-*.json"))


def _row(name, w):
    return "".join(str(c).ljust(x) for c, x in zip(name, w))


def offline_status():
    prods = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}
    files = collection_files()
    seen_any = set()
    print("=" * 72)
    print("SCRAPED COLLECTIONS")
    print("=" * 72)
    w = [22, 12, 10, 9, 9]
    print(_row(["collection", "discovered", "scraped", "reviews", "%done"], w))
    print("-" * sum(w))
    tot_disc = tot_scr = tot_rev = 0
    for f in files:
        name = f.stem[len("collection-"):]
        slugs = [r.get("slug") for r in (hc.read_json(f, []) or []) if r.get("slug")]
        disc = len(slugs)
        scraped = sum(1 for s in slugs if (hc.RAW / _safe(s) / "next_data.json").exists())
        revs = sum(1 for s in slugs if (hc.REVIEWS / (_safe(s) + ".json")).exists())
        pct = ("%d%%" % round(100 * scraped / disc)) if disc else "-"
        print(_row([name, disc, scraped, revs, pct], w))
        seen_any.update(slugs)
        tot_disc += disc; tot_scr += scraped; tot_rev += revs
    print("-" * sum(w))
    print(_row(["TOTAL (rows)", tot_disc, tot_scr, tot_rev, ""], w))

    # unique (cross-listed counted once)
    uniq = len(seen_any)
    raw_dirs = sum(1 for _ in hc.RAW.iterdir()) if hc.RAW.exists() else 0
    rev_files = len(list(hc.REVIEWS.glob("*.json")))
    total_reviews = sum((hc.read_json(x, {}) or {}).get("migrated_count", 0)
                        for x in hc.REVIEWS.glob("*.json"))
    cross = tot_disc - uniq
    print("\n" + "=" * 72)
    print("OVERALL")
    print("=" * 72)
    print("  unique products discovered : %d" % uniq)
    print("  cross-listed (in >1 coll)  : %d  (scraped once, never twice)" % cross)
    print("  products scraped (raw)     : %d" % raw_dirs)
    print("  products normalized        : %d" % len(prods))
    print("  review files / reviews     : %d / %d" % (rev_files, total_reviews))
    sw = hc.read_json(hc.OUTPUT / "pdp" / "pdp_swatch_hex_map.json", {}) or {}
    print("  resolved swatch colors     : %d" % len([k for k in sw if not k.startswith("_")]))

    # build outputs
    print("\nBUILD OUTPUTS (active run = %s):" % hc.RUN)
    for rel in ["halara-import.xlsx", "batch120/batch120-import.xlsx",
                "pilot/leggings-import.xlsx"]:
        p = hc.OUTPUT / rel
        print("  [%s] %s" % ("x" if p.exists() else " ", rel))
    revdir = hc.OUTPUT / "reviews"
    print("  review CSVs emitted        : %d" % (len(list(revdir.glob("*.csv"))) if revdir.exists() else 0))


def new_vs_scraped():
    print("\nconfig/collections.txt vs already-scraped:")
    if not hc.COLLECTIONS.exists():
        print("  (no collections.txt)"); return
    for line in hc.COLLECTIONS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        handle = re.sub(r"^https?://[^/]+/collections/", "", line).split("?")[0].strip("/")
        f = hc.DATA / ("collection-%s.json" % handle)
        if f.exists():
            n = len(hc.read_json(f, []) or [])
            print("  [SCRAPED] %-22s %d products  (skip; use --force to re-crawl)" % (handle, n))
        else:
            print("  [NEW]     %-22s -> will crawl" % handle)


def store_status():
    import upload_shopify_draft as U
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    q = """query{collections(first:250){edges{node{title handle productsCount{count}}}}}"""
    rows = [(e["node"]["title"], e["node"]["handle"], e["node"]["productsCount"]["count"])
            for e in sp.call(q)["collections"]["edges"]]
    # focus on our category + offer collections, but show all with >0
    print("\n" + "=" * 72)
    print("LIVE STORE COLLECTIONS (title | handle | products)")
    print("=" * 72)
    want = {"leggings", "shorts", "joggers", "denim", "dresses-skirts", "dresses-and-skirts",
            "tops", "buy-2-get-1-free"}
    for title, handle, n in sorted(rows, key=lambda r: -r[2]):
        star = " *" if handle in want else ""
        print("  %-30s %-28s %4d%s" % (title[:30], handle[:28], n, star))
    print("  (* = a pipeline category/offer collection)")
    # celeste- product status breakdown
    e = sp.call('{products(first:120,query:"handle:celeste-*"){edges{node{status}}}}')["products"]["edges"]
    from collections import Counter
    print("\n  celeste-* products in store: %d  %s"
          % (len(e), dict(Counter(x["node"]["status"] for x in e))))


def main(argv):
    offline_status()
    if "--new" in argv:
        new_vs_scraped()
    if "--store" in argv:
        store_status()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
