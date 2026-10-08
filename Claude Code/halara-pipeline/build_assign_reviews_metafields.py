"""Assign each product a DISJOINT set of <=100 reviews from its category pool and
store them as a product metafield custom.celeste_reviews (json) for Liquid render.

Phases (flags):
  (default)        DRY: pull handles, assign, report sizes/disjointness. No writes.
  --define         create the custom.celeste_reviews metafield definition (json).
  --write [--limit N]  write metafields (GraphQL metafieldsSet, batched).
  --csv PATH       also emit the combined pre-assigned CSV (real handles).

Env: SHOPIFY_SHOP, SHOPIFY_ADMIN_TOKEN.  Source CSVs read from --downloads dir.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

import requests

API_VERSION = "2024-10"
NS, KEY = "custom", "celeste_reviews"
CAP = 100
BODY_MAX = 220  # trim review_body in the metafield to bound size; card has read-more

# category -> (collection handle, [pool csv filenames batch1 + batch2])
CATS = {
    "leggings":       ("leggings",        ["celeste_reviews_leggings.csv", "celeste_reviews_batch2_leggings_with_images.csv"]),
    "joggers":        ("joggers",         ["celeste_reviews_joggers.csv", "celeste_reviews_batch2_joggers.csv"]),
    "dresses_skirts": ("dresses-skirts",  ["celeste_reviews_dresses_skirts.csv", "celeste_reviews_batch2_dresses_skirts.csv"]),
    "tops":           ("tops",            ["celeste_reviews_tops.csv", "celeste_reviews_batch2_tops.csv"]),
    "denim":          ("denim",           ["celeste_reviews_denim.csv", "celeste_reviews_batch2_denim.csv"]),
}

# (full CSV field, short JSON key) — short keys keep the metafield well under 64 KB.
FIELDS = [
    ("reviewer_name", "n"), ("rating", "r"), ("review_title", "t"), ("review_body", "b"),
    ("review_date", "d"), ("sort_date", "sd"), ("verified_buyer", "v"), ("incentivized", "inc"),
    ("size_purchased", "sz"), ("usual_size", "us"), ("reviewer_height", "h"), ("height_group", "hg"),
    ("reviewer_weight", "w"), ("body_type", "bt"), ("fit_value", "f"), ("color_purchased", "c"),
    ("keywords", "kw"), ("image_1_url", "img"), ("helpful_count", "hc"),
]


def env():
    s, t = os.environ.get("SHOPIFY_SHOP"), os.environ.get("SHOPIFY_ADMIN_TOKEN")
    if not s or not t:
        raise SystemExit("Set SHOPIFY_SHOP and SHOPIFY_ADMIN_TOKEN.")
    return s, t


def gql(shop, token, query, variables=None):
    r = requests.post(f"https://{shop}/admin/api/{API_VERSION}/graphql.json",
                      headers={"X-Shopify-Access-Token": token, "Content-Type": "application/json"},
                      json={"query": query, "variables": variables or {}}, timeout=120)
    r.raise_for_status()
    d = r.json()
    if d.get("errors"):
        raise SystemExit("GraphQL errors: " + json.dumps(d["errors"], indent=2))
    return d["data"]


def fetch_handles(shop, token, coll_handle):
    out, cursor = [], None
    q = """query($h:String!,$a:String){ collectionByHandle(handle:$h){
      products(first:100, after:$a){ pageInfo{hasNextPage endCursor} nodes{ id handle title } } } }"""
    while True:
        c = gql(shop, token, q, {"h": coll_handle, "a": cursor})["collectionByHandle"]
        if not c:
            return out
        p = c["products"]
        out += [{"id": n["id"], "handle": n["handle"], "title": n["title"]} for n in p["nodes"]]
        if not p["pageInfo"]["hasNextPage"]:
            return out
        cursor = p["pageInfo"]["endCursor"]


def load_pool(downloads, files):
    pool = []
    for fn in files:
        fp = Path(downloads) / fn
        if not fp.exists():
            print(f"  WARN missing pool file: {fp}")
            continue
        with open(fp, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                body = (row.get("review_body") or "").strip()
                if not body or not (row.get("rating") or "").strip():
                    continue
                pool.append(row)
    return pool


def compact(row, rid):
    o = {"id": rid}
    for full, short in FIELDS:
        v = (row.get(full) or "").strip()
        if full == "review_body" and len(v) > BODY_MAX:
            v = v[:BODY_MAX].rsplit(" ", 1)[0] + "…"
        if v:
            o[short] = v
    return o


def rating_of(r):
    try:
        return int(float((r.get("rating") or "0").strip()))
    except ValueError:
        return 0


def hash01(s):
    return (int(hashlib.md5(s.encode()).hexdigest()[:8], 16) % 100000) / 100000.0


def assign(shop, token, downloads):
    """Disjoint per product, but each product gets a DIFFERENT count of sub-5★
    reviews (spread by a per-handle weight) so averages vary realistically."""
    result = {}
    for cat, (coll, files) in CATS.items():
        pool = load_pool(downloads, files)
        rng = random.Random(int(hashlib.md5(cat.encode()).hexdigest()[:8], 16))
        pool = sorted(pool, key=lambda r: r.get("review_id", ""))
        rng.shuffle(pool)

        fives = [r for r in pool if rating_of(r) == 5]
        low = sorted([r for r in pool if rating_of(r) < 5], key=lambda r: rating_of(r))
        rng.shuffle(fives)
        rng.shuffle(low)

        prods = sorted(fetch_handles(shop, token, coll), key=lambda p: p["handle"])
        P = len(prods)
        # Distribute the limited low-star supply across products by per-handle weight
        # (largest-remainder), so each product's count of sub-5★ reviews differs.
        weights = [hash01(p["handle"]) for p in prods]
        sw = sum(weights) or 1.0
        T = min(len(low), P * CAP)
        raw = [w / sw * T for w in weights]
        x = [int(v) for v in raw]
        for i in sorted(range(P), key=lambda i: raw[i] - x[i], reverse=True)[: T - sum(x)]:
            x[i] += 1

        per = {}
        li = vi = 0
        avgs = []
        for idx, prod in enumerate(prods):
            nlow = min(x[idx], CAP, len(low) - li)
            chosen = low[li:li + nlow]; li += nlow
            n5 = CAP - len(chosen)
            chosen = chosen + fives[vi:vi + n5]; vi += n5
            # Interleave so sub-5★ aren't all clustered; deterministic per handle.
            prng = random.Random(int(hashlib.md5((prod["handle"] + "#mix").encode()).hexdigest()[:8], 16))
            prng.shuffle(chosen)
            reviews = [compact(r, f"{prod['handle']}-{n+1}") for n, r in enumerate(chosen)]
            per[prod["handle"]] = {"id": prod["id"], "title": prod["title"], "reviews": reviews}
            avgs.append(sum(rating_of(r) for r in chosen) / len(chosen) if chosen else 0)

        result[cat] = {"pool": len(pool), "products": prods, "need": P * CAP,
                       "disjoint": P * CAP <= len(pool), "per": per,
                       "avg_min": min(avgs) if avgs else 0,
                       "avg_max": max(avgs) if avgs else 0,
                       "avg_mean": sum(avgs) / len(avgs) if avgs else 0}
    return result


def report(data):
    print("\n%-16s %8s %8s %8s   %-22s %s" % ("category", "products", "pool", "disjoint", "avg (min/mean/max)", "max_kb"))
    total_prod = 0
    maxkb_all = 0
    for cat, d in data.items():
        sizes = [len(json.dumps(v["reviews"], ensure_ascii=False).encode()) for v in d["per"].values()]
        maxkb = (max(sizes) / 1024) if sizes else 0
        maxkb_all = max(maxkb_all, maxkb)
        total_prod += len(d["products"])
        print("%-16s %8d %8d %8s   %4.2f / %4.2f / %4.2f      %.1f" % (
            cat, len(d["products"]), d["pool"], "YES" if d["disjoint"] else "no",
            d["avg_min"], d["avg_mean"], d["avg_max"], maxkb))
    print(f"\ntotal products: {total_prod} | largest per-product JSON: {maxkb_all:.1f} KB "
          f"({'OK <64KB' if maxkb_all < 60 else 'TOO BIG — trim'})")


def define_metafield(shop, token):
    m = gql(shop, token, """
      mutation($d:MetafieldDefinitionInput!){ metafieldDefinitionCreate(definition:$d){
        createdDefinition{ id name } userErrors{ field message code } } }""",
      {"d": {"name": "Celeste Reviews", "namespace": NS, "key": KEY,
             "type": "json", "ownerType": "PRODUCT",
             "access": {"storefront": "PUBLIC_READ"}}})["metafieldDefinitionCreate"]
    errs = [e for e in m["userErrors"] if e.get("code") != "TAKEN"]
    if errs:
        raise SystemExit("definition errors: " + json.dumps(m["userErrors"]))
    print("metafield definition ready: %s.%s (json)%s" %
          (NS, KEY, " [already existed]" if m["userErrors"] else ""))


def write_metafields(shop, token, data, limit=None):
    items = []
    for cat, d in data.items():
        for handle, v in d["per"].items():
            items.append((v["id"], v["reviews"]))
    if limit:
        items = items[:limit]
    print(f"writing {len(items)} product metafields...")
    B = 25
    mut = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
      metafields{ id } userErrors{ field message } } }"""
    done = 0
    for i in range(0, len(items), B):
        batch = items[i:i + B]
        mf = [{"ownerId": pid, "namespace": NS, "key": KEY, "type": "json",
               "value": json.dumps(revs, ensure_ascii=False)} for pid, revs in batch]
        res = gql(shop, token, mut, {"m": mf})["metafieldsSet"]
        if res["userErrors"]:
            print("  batch errors:", json.dumps(res["userErrors"])[:500])
        done += len(res["metafields"])
        print(f"  {done}/{len(items)} written")
        time.sleep(0.4)
    print(f"DONE. {done} metafields written.")


def write_csv(data, path):
    cols = ["review_id", "product_handle"] + [f for f, _ in FIELDS]
    n = 0
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for cat, d in data.items():
            for handle, v in d["per"].items():
                for r in v["reviews"]:
                    row = {"product_handle": handle, "review_id": r.get("id", "")}
                    for full, short in FIELDS:
                        row[full] = r.get(short, "")
                    w.writerow(row)
                    n += 1
    print(f"combined CSV written: {path} ({n} rows)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--downloads", default=str(Path.home() / "Downloads"))
    ap.add_argument("--define", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--csv")
    a = ap.parse_args()
    shop, token = env()

    data = assign(shop, token, a.downloads)
    report(data)
    if a.csv:
        write_csv(data, a.csv)
    if a.define:
        define_metafield(shop, token)
    if a.write:
        write_metafields(shop, token, data, a.limit)


if __name__ == "__main__":
    main()
