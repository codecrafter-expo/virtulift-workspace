# -*- coding: utf-8 -*-
"""Raise every ACTIVE apparel variant at or below $19.95 to $29.95.

Compare-at rises by the SAME DOLLAR AMOUNT the price did (owner's choice,
2026-10-08), so a $19.95/$49.99 product becomes $29.95/$59.99 and a $17.95 one
becomes $29.95/$61.99. The alternative - scaling compare-at by the same ratio -
was rejected because it produced $82.99 anchors on biker shorts.

NOT TOUCHED, by explicit instruction:
  * anything priced $0.00            (Free Gift - Canvas Reusable Tote Bag)
  * Shipping protection      $4.95
  * Belt Bag Fanny Pack      $12.95
and, because they are not on the website, any product that is not ACTIVE
(13 DRAFT products, 752 variants).

TWO TRAPS THIS GUARDS AGAINST, both learned the hard way on this store:

1. `productVariantsBulkUpdate` rejects the ENTIRE call if one variant in it is
   invalid, and reports success for the rest of the run. A previous price job
   silently skipped 23 variants that way. So every variant is validated BEFORE
   anything is sent, and the run aborts rather than sending a batch that might
   be refused whole.
2. A compare-at at or below the new price would render a strike that makes the
   product look cheaper than it is. Training Cropped Leggings sits at $24.99
   compare, below the $29.95 target, so it is checked explicitly.

Price endings follow the store rule: sale prices end .95, was-prices end .99
([[celeste-price-endings-rule]]). $29.95 is a sale ending, which is correct
because every one of these products carries a compare-at.

    python apply_floor_price.py                 # dry run + snapshot
    python apply_floor_price.py --write
    python apply_floor_price.py --rollback SNAPSHOT-floor-price-<stamp>.csv --write
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from datetime import datetime

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

THRESHOLD = 1995      # inclusive
TARGET = 2995
EXCLUDE_WORDS = ("free gift", "belt bag", "fanny", "shipping protection")

READ = """query($c:String){ productVariants(first:250, after:$c){
  pageInfo{ hasNextPage endCursor }
  nodes{ id price compareAtPrice
    product{ id handle title status } } } }"""

BULK = """mutation($productId:ID!, $variants:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$productId, variants:$variants){
    productVariants{ id price compareAtPrice }
    userErrors{ field message } } }"""


def c(x):
    return None if x in (None, "") else int(round(float(x) * 100))


def money(x):
    return "$%.2f" % (x / 100.0)


def to99(x):
    """Nearest .99 ending; never returns less than 99c."""
    base = (x // 100) * 100
    a, b = base + 99, base - 1
    if b < 99:
        return a
    return a if abs(a - x) <= abs(x - b) else b


def fetch_all():
    out, cur = [], None
    while True:
        d = gql(READ, {"c": cur})["productVariants"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def in_scope(v):
    p = v["product"]
    if p["status"] != "ACTIVE":
        return False
    pc = c(v["price"])
    if pc is None or pc > THRESHOLD or pc == 0:
        return False
    low = p["title"].lower()
    if any(w in low for w in EXCLUDE_WORDS):
        return False
    return True


def plan(rows):
    out = []
    for v in rows:
        old_p = c(v["price"])
        old_c = c(v["compareAtPrice"])
        bump = TARGET - old_p
        new_c = to99(old_c + bump) if old_c else None
        out.append({
            "variant_id": v["id"], "product_id": v["product"]["id"],
            "handle": v["product"]["handle"], "title": v["product"]["title"],
            "old_price": old_p, "new_price": TARGET,
            "old_compare": old_c if old_c else "", "new_compare": new_c if new_c else "",
        })
    return out


def validate(rows):
    bad = []
    for r in rows:
        if r["new_price"] <= 0:
            bad.append((r["handle"], "non-positive price"))
        if r["new_compare"] == "":
            # the store rule ties a .95 ending to being on sale
            bad.append((r["handle"], "no compare-at: $29.95 would break the .95/.99 rule"))
        elif r["new_compare"] <= r["new_price"]:
            bad.append((r["handle"], "compare-at %s is not above the new price %s"
                        % (money(r["new_compare"]), money(r["new_price"]))))
    return bad


def apply(rows, label):
    by_prod = defaultdict(list)
    for r in rows:
        v = {"id": r["variant_id"], "price": "%.2f" % (r["new_price"] / 100.0)}
        if r["new_compare"] != "":
            v["compareAtPrice"] = "%.2f" % (r["new_compare"] / 100.0)
        by_prod[r["product_id"]].append(v)

    sent = 0
    for pid, variants in by_prod.items():
        for i in range(0, len(variants), 250):
            chunk = variants[i:i + 250]
            res = gql(BULK, {"productId": pid, "variants": chunk})["productVariantsBulkUpdate"]
            errs = res.get("userErrors") or []
            if errs:
                # the whole call was refused - say so loudly, do not continue quietly
                print("  REFUSED for %s (%d variants):" % (pid, len(chunk)))
                for e in errs[:6]:
                    print("     %s %s" % (e.get("field"), e.get("message")))
                raise SystemExit("aborting: %s left partially applied, "
                                 "roll back with the snapshot" % label)
            sent += len(res["productVariants"])
    return sent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--rollback")
    a = ap.parse_args()

    if a.rollback:
        rows = []
        for r in csv.DictReader(open(a.rollback, encoding="utf-8")):
            rows.append({
                "variant_id": r["variant_id"], "product_id": r["product_id"],
                "handle": r["handle"], "title": r["title"],
                "new_price": int(r["old_price"]),
                "new_compare": int(r["old_compare"]) if r["old_compare"] else "",
                "old_price": int(r["new_price"]),
                "old_compare": int(r["new_compare"]) if r["new_compare"] else "",
            })
        print("ROLLBACK: restoring %d variants from %s" % (len(rows), a.rollback))
        if not a.write:
            print("DRY RUN. add --write.")
            return
        print("restored %d" % apply(rows, "rollback"))
        return

    allv = fetch_all()
    rows = [v for v in allv if in_scope(v)]
    p = plan(rows)
    print("catalogue variants      : %d" % len(allv))
    print("in scope (<= %s, ACTIVE): %d variants across %d products"
          % (money(THRESHOLD), len(p), len({r["handle"] for r in p})))

    bad = validate(p)
    if bad:
        print("\nVALIDATION FAILED - nothing sent:")
        for h, why in bad[:20]:
            print("   %-50s %s" % (h[:50], why))
        sys.exit(1)

    by_h = defaultdict(list)
    for r in p:
        by_h[r["handle"]].append(r)
    print("\n%-44s %4s  %-18s -> %-18s" % ("product", "var", "now", "after"))
    print("-" * 94)
    for h, rs in sorted(by_h.items(), key=lambda kv: kv[1][0]["title"]):
        r = rs[0]
        print("%-44s %4d  %-18s -> %-18s"
              % (r["title"][:44], len(rs),
                 "%s / %s" % (money(r["old_price"]),
                              money(r["old_compare"]) if r["old_compare"] else "none"),
                 "%s / %s" % (money(r["new_price"]),
                              money(r["new_compare"]) if r["new_compare"] else "none")))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    snap = os.path.join(HERE, "SNAPSHOT-floor-price-%s.csv" % stamp)
    with open(snap, "w", encoding="utf-8", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=["variant_id", "product_id", "handle", "title",
                                            "old_price", "new_price",
                                            "old_compare", "new_compare"])
        wtr.writeheader()
        wtr.writerows(p)
    print("\nrollback snapshot: %s" % snap)

    if not a.write:
        print("\nDRY RUN - nothing written. Re-run with --write.")
        return

    sent = apply(p, "forward run")
    print("\nupdated %d variants" % sent)

    # read back: a mutation that reports success has still returned stale values
    after = {v["id"]: v for v in fetch_all()}
    bad = []
    for r in p:
        v = after.get(r["variant_id"])
        if not v:
            bad.append((r["handle"], "variant missing on read-back"))
            continue
        if c(v["price"]) != r["new_price"]:
            bad.append((r["handle"], "price %s want %s"
                        % (v["price"], money(r["new_price"]))))
        elif r["new_compare"] != "" and c(v["compareAtPrice"]) != r["new_compare"]:
            bad.append((r["handle"], "compare %s want %s"
                        % (v["compareAtPrice"], money(r["new_compare"]))))
    print("verify: %d/%d confirmed" % (len(p) - len(bad), len(p)))
    for h, why in bad[:15]:
        print("   MISMATCH %-40s %s" % (h[:40], why))
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
