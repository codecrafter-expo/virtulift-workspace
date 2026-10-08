# -*- coding: utf-8 -*-
"""Normalise every Shopify price ending: sale .95, non-sale .99.

THE RULE (as specified by the owner, 2026-10-06)
    sale price      -> ends .95     (what the customer pays, when discounted)
    non-sale price  -> ends .99     (the compare-at, and the price of anything
                                     not currently discounted)

A variant counts as ON SALE when it carries a compareAtPrice greater than its
price. Then price -> .95 and compareAtPrice -> .99. A variant with no compare-at
is not on sale, so its own price is the non-sale price and goes to .99.

ROUNDING
Nearest value with the required ending, choosing the smaller move:
    candidates = floor($) + end, floor($) - 1 + end
$20.00 -> $19.95 (down 5c), not $20.95 (up 95c). Largest possible move is 50c.

SAFETY
  - Writes a full snapshot CSV of every current price/compareAt BEFORE touching
    anything. That file is the rollback; revert_price_endings.py replays it.
  - Refuses any variant where the new price would meet or exceed the new
    compare-at, which would turn a sale into a nonsense. (Dry run: 0 such.)
  - Dry run by default. --write is required to send anything.

Usage:
  python apply_price_endings.py                 # dry run, writes the snapshot
  python apply_price_endings.py --write         # execute
  python apply_price_endings.py --write --status ACTIVE   # restrict if wanted
"""
import sys, os, csv, json, time, argparse

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

PRODUCTS = """query($c:String){ products(first:50, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ id handle title status
    variants(first:250){ pageInfo{hasNextPage endCursor} nodes{ id title price compareAtPrice } } } } }"""

MORE_VARIANTS = """query($id:ID!,$c:String){ product(id:$id){ handle status
  variants(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ id title price compareAtPrice } } } }"""

BULK = """mutation($pid:ID!,$vars:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$pid, variants:$vars){
    userErrors{ field message } } }"""


def cents(x):
    return None if x in (None, "") else int(round(float(x) * 100))


def to_end(c, end):
    """Nearest value ending in `end` cents; ties go to the higher candidate.

    Never returns a negative: under $1 the lower candidate is below zero, and
    Shopify rejects the whole bulk call when one variant in it is negative,
    which silently takes that product's other variants down with it.
    """
    base = (c // 100) * 100
    a, b = base + end, base - 100 + end
    if b < 0:
        return a
    return a if abs(a - c) <= abs(c - b) else b


def money(c):
    return "" if c is None else f"{c / 100:.2f}"


def fetch_all():
    rows, cur = [], None
    big = []
    while True:
        d = gql(PRODUCTS, {"c": cur})["products"]
        for n in d["nodes"]:
            v = n["variants"]
            for x in v["nodes"]:
                rows.append([n["id"], n["handle"], n["title"], n["status"],
                             x["id"], x["title"], cents(x["price"]), cents(x["compareAtPrice"])])
            if v["pageInfo"]["hasNextPage"]:
                big.append((n["id"], v["pageInfo"]["endCursor"]))
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    # Liquid/GraphQL page at 250; nine products here exceed that.
    for pid, after in big:
        c2 = after
        while True:
            d = gql(MORE_VARIANTS, {"id": pid, "c": c2})["product"]
            v = d["variants"]
            for x in v["nodes"]:
                rows.append([pid, d["handle"], "", d["status"],
                             x["id"], x["title"], cents(x["price"]), cents(x["compareAtPrice"])])
            if not v["pageInfo"]["hasNextPage"]:
                break
            c2 = v["pageInfo"]["endCursor"]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--status", default=None, help="only this status (ACTIVE/DRAFT/ARCHIVED)")
    a = ap.parse_args()

    print("reading every product variant ...")
    rows = fetch_all()
    print(f"  {len(rows)} variants across {len({r[0] for r in rows})} products")

    snap = os.path.join(HERE, "SNAPSHOT-prices-before.csv")
    if os.path.exists(snap):
        print(f"  snapshot already exists, keeping the original: {os.path.basename(snap)}")
    else:
        with open(snap, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["product_id", "handle", "status", "variant_id", "variant_title",
                        "price", "compare_at_price"])
            for pid, h, t, st, vid, vt, p, c in rows:
                w.writerow([pid, h, st, vid, vt, money(p), money(c)])
        print(f"  snapshot -> {os.path.basename(snap)}  ({len(rows)} rows)  THIS IS THE ROLLBACK")

    plan, refused = {}, []
    changed = 0
    for pid, h, t, st, vid, vt, p, c in rows:
        if a.status and st != a.status:
            continue
        # A free gift has no price ending to normalise, and moving it off zero
        # would break the gift. Two exist: the auto-added Belt Bag and a Free
        # Gift tote variant.
        if p == 0:
            continue
        on_sale = c is not None and c > p
        np_ = to_end(p, 95 if on_sale else 99)
        nc_ = to_end(c, 99) if on_sale else c
        if on_sale and nc_ is not None and nc_ <= np_:
            refused.append((h, vid, p, c, np_, nc_))
            continue
        if np_ == p and (not on_sale or nc_ == c):
            continue
        item = {"id": vid, "price": f"{np_ / 100:.2f}"}
        if on_sale:
            item["compareAtPrice"] = f"{nc_ / 100:.2f}"
        plan.setdefault(pid, []).append(item)
        changed += 1

    print(f"\nwould change {changed} variants across {len(plan)} products")
    print(f"refused (new price >= new compare-at): {len(refused)}")
    for r in refused[:5]:
        print("   ", r)

    if not a.write:
        print("\nDRY RUN - nothing sent. Re-run with --write.")
        return

    print("\nwriting ...")
    done = 0
    errs = []
    t0 = time.time()
    for i, (pid, items) in enumerate(plan.items(), 1):
        for j in range(0, len(items), 250):
            chunk = items[j:j + 250]
            r = gql(BULK, {"pid": pid, "vars": chunk})
            ue = r["productVariantsBulkUpdate"]["userErrors"]
            if ue:
                errs.append((pid, ue[:2]))
            else:
                done += len(chunk)
        if i % 25 == 0 or i == len(plan):
            print(f"   {i}/{len(plan)} products   {done} variants   {time.time() - t0:.0f}s")
    print(f"\nupdated {done} variants; {len(errs)} products returned errors")
    for e in errs[:5]:
        print("   ", e)


if __name__ == "__main__":
    main()
