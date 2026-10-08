# -*- coding: utf-8 -*-
"""Re-derive custom.offer_family from true collection membership. DRY RUN by default.

WHY
`custom.offer_family` is what `snippets/cl-offer.liquid` turns into the red offer
pill in the buybox, the cross-sell card promos, the cross-sell tab headings and
the Shop the Look card promos:

    b2g1f   -> "Buy 2, Get 1 Free"
    volume  -> "Buy 2, 10% Off | Buy 3, 20% Off"
    pack59  -> "Buy 2 For $59, 4 For $118"
    pack69  -> "Buy 2 For $69, 4 For $138"
    pack    -> (deliberately unlabelled)

The DISCOUNT comes from collection membership. Where the two disagree, the pill
promises a discount checkout will not honour.

Reported by the owner 2026-10-07 on Sculpt Twist Crop Tank: the pill says
"Buy 2, 10% Off | Buy 3, 20% Off" while the quantity break says "Buy 2, Get 1
Free". Settled by adding to cart on the live storefront:

    qty 1  $19.95   no discount
    qty 2  $39.90   NO DISCOUNT AT ALL  <- the pill's "Buy 2, 10% Off" pays nothing
    qty 3  $39.90   Shopify: "Buy 2, Get 1 Free -$19.95"
    qty 4  $59.85   Shopify: "Buy 2, Get 1 Free -$19.95"

So the pill is wrong and the quantity break is right.

WHY THE THEME DOES NOT SELF-HEAL
cl-offer.liquid re-derives the family from collections ONLY when the metafield is
blank or 'none' - deliberately, because Liquid's `product.collections` is capped
and a re-check would wrongly clear the products whose offer collection sits past
the cap. A WRONG value is therefore trusted forever. That is why this has to be
fixed in the data.

PRECEDENCE below is copied from that snippet's own fallback, so this script and
the theme can never disagree about what a product's family is.

    python tools/fix_offer_family.py            # dry run, writes a snapshot
    python tools/fix_offer_family.py --write    # apply
    python tools/fix_offer_family.py --rollback <snapshot.csv>
"""
import argparse
import csv
import os
import sys
from datetime import datetime

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")

# Exactly the order in snippets/cl-offer.liquid's fallback loop. Do not reorder.
PRECEDENCE = [
    ("buy-2-get-1-free", "b2g1f"),
    ("offer-volume-break", "volume"),
    ("tc-ladder-leggings-core", "pack"),
    ("offer-2for59-3495", "pack59"),
    ("offer-2for59-3995", "pack59"),
    ("offer-2for69-3995", "pack69"),
    ("offer-2for69-4495", "pack69"),
]
OFFER_COLLS = [c for c, _ in PRECEDENCE]

COLL = """query($h:String!,$c:String){ collectionByHandle(handle:$h){
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ id handle title status
      metafield(namespace:"custom", key:"offer_family"){ id value type }
      collections(first:60){ nodes{ handle } } } } } }"""

SET = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
  metafields{ key value ownerType } userErrors{ field message } } }"""


def members(handle):
    out, cur = [], None
    while True:
        c = gql(COLL, {"h": handle, "c": cur})["collectionByHandle"]
        if not c:
            return []
        p = c["products"]
        out += p["nodes"]
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur = p["pageInfo"]["endCursor"]
    return out


def correct_family(cols):
    for handle, fam in PRECEDENCE:
        if handle in cols:
            return fam
    return None


def collect():
    seen = {}
    for ch in OFFER_COLLS:
        for p in members(ch):
            seen.setdefault(p["handle"], p)
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--rollback")
    a = ap.parse_args()

    if a.rollback:
        rows = list(csv.DictReader(open(a.rollback, encoding="utf-8")))
        print("rolling back %d product(s) from %s" % (len(rows), a.rollback))
        mf = [{"ownerId": r["id"], "namespace": "custom", "key": "offer_family",
               "type": r["type"] or "single_line_text_field", "value": r["was"]}
              for r in rows if r["was"]]
        if not a.write:
            for r in rows:
                print("   %-46s -> %r" % (r["handle"][:46], r["was"]))
            print("\nDRY RUN. add --write to apply.")
            return
        res = gql(SET, {"m": mf})["metafieldsSet"]
        for e in res.get("userErrors") or []:
            print("  ERROR %s" % e)
        print("restored %d" % len(res["metafields"]))
        return

    seen = collect()
    changes, ok, skipped = [], 0, 0
    for h, p in seen.items():
        if p["status"] != "ACTIVE":
            skipped += 1
            continue
        cols = {c["handle"] for c in p["collections"]["nodes"]}
        should = correct_family(cols)
        if not should:
            skipped += 1
            continue
        mfo = p.get("metafield") or {}
        have = mfo.get("value")
        if have == should:
            ok += 1
            continue
        changes.append({
            "id": p["id"], "handle": h, "title": p["title"],
            "collection": next(c for c, f in PRECEDENCE if c in cols),
            "was": have or "", "now": should,
            "type": mfo.get("type") or "single_line_text_field",
        })

    print("active products with an offer : %d" % (len(seen) - skipped))
    print("already correct               : %d" % ok)
    print("TO CHANGE                     : %d" % len(changes))
    if not changes:
        print("\nnothing to do.")
        return

    print("\n%-44s %-22s %-9s -> %s" % ("product", "offer collection", "pill now", "pill after"))
    print("-" * 100)
    for c in changes:
        print("%-44s %-22s %-9s -> %s"
              % (c["title"][:44], c["collection"], c["was"] or "(unset)", c["now"]))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    snap = os.path.join(ROOT, "SNAPSHOT-offer-family-%s.csv" % stamp)
    with open(snap, "w", encoding="utf-8", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=["id", "handle", "title", "collection",
                                            "was", "now", "type"])
        wtr.writeheader()
        wtr.writerows(changes)
    print("\nrollback snapshot: %s" % snap)

    if not a.write:
        print("\nDRY RUN - nothing was written. Re-run with --write to apply.")
        return

    mf = [{"ownerId": c["id"], "namespace": "custom", "key": "offer_family",
           "type": c["type"], "value": c["now"]} for c in changes]
    for i in range(0, len(mf), 25):
        res = gql(SET, {"m": mf[i:i + 25]})["metafieldsSet"]
        for e in res.get("userErrors") or []:
            print("  ERROR %s" % e)
        print("  wrote %d" % len(res["metafields"]))

    # read back
    after = collect()
    bad = []
    for c in changes:
        p = after.get(c["handle"])
        got = (p.get("metafield") or {}).get("value") if p else None
        if got != c["now"]:
            bad.append((c["handle"], got, c["now"]))
    print("\nverify: %d/%d confirmed" % (len(changes) - len(bad), len(changes)))
    for h, got, want in bad:
        print("  MISMATCH %s got %r want %r" % (h, got, want))
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
