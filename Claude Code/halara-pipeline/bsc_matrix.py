# -*- coding: utf-8 -*-
"""Write the COMPLETE variant matrix to custom.pdp_variant_matrix.

WHY. Liquid's `product.variants` stops at 250, and so does /products/<handle>.js.
Seven of the imported products have more than that (up to 541), so the PDP's
variant switcher only ever sees the first 250: pick a colour whose combinations
sit past the cut and findVariant() returns null, the size tiles grey out and Add
to Bag is dead. Neither storefront surface can supply the rest, so the full list
has to travel as data.

ENCODING. A metafield is capped at 64 KB, and the raw consumer shape (id, title,
available, price, compare_at_price, option1..3, options) is ~150 bytes a row -
541 rows would not fit. So values are dictionary-encoded and the rows carry
indices; the PDP expands them back to the exact shape the switcher already reads.

  {"n":["Color","Size Type","Size"],
   "o":[[colour values],[axis values],[size values]],
   "v":[[variantId, i1, i2, i3, priceCents, compareCents|null, available01], ...]}

  python bsc_matrix.py plan
  python bsc_matrix.py push [--limit N] [--min 0]     # --min 0 writes every product
"""
from __future__ import annotations

import json
import sys

import halara_common as hc
import upload_shopify_draft as U

VARIANT_PAGE = """query($id:ID!,$n:Int!,$after:String){product(id:$id){
  handle variantsCount{count}
  options{name position}
  variants(first:$n,after:$after){pageInfo{hasNextPage endCursor}
    nodes{id title availableForSale price compareAtPrice
      selectedOptions{name value}}}}}"""

BY_HANDLE = """query($q:String!){products(first:1,query:$q){edges{node{id handle}}}}"""

MSET = """mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){
  metafields{key} userErrors{field message}}}"""

MAX_BYTES = 64_000


def sp_client():
    s, t = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    return U.Shopify(s, t, U.API_VERSION)


def cents(v):
    if v in (None, ""):
        return None
    return int(round(float(v) * 100))


def build(sp, pid):
    opts, rows, after = None, [], None
    handle, total = None, 0
    while True:
        r = sp.call(VARIANT_PAGE, {"id": pid, "n": 250, "after": after})["product"]
        handle = r["handle"]
        total = r["variantsCount"]["count"]
        if opts is None:
            opts = [o["name"] for o in sorted(r["options"], key=lambda x: x["position"])]
        for v in r["variants"]["nodes"]:
            sel = {o["name"]: o["value"] for o in v["selectedOptions"]}
            rows.append((int(v["id"].rsplit("/", 1)[-1]),
                         [sel.get(n) for n in opts],
                         cents(v["price"]), cents(v["compareAtPrice"]),
                         1 if v["availableForSale"] else 0))
        if not r["variants"]["pageInfo"]["hasNextPage"]:
            break
        after = r["variants"]["pageInfo"]["endCursor"]

    # dictionary-encode each option's values, preserving first-seen order
    dicts = [[] for _ in opts]
    index = [{} for _ in opts]
    for _vid, vals, _p, _c, _a in rows:
        for i, val in enumerate(vals):
            if val is not None and val not in index[i]:
                index[i][val] = len(dicts[i])
                dicts[i].append(val)

    v = []
    for vid, vals, price, cmp_, avail in rows:
        idx = [index[i].get(val, -1) for i, val in enumerate(vals)]
        v.append([vid] + idx + [price, cmp_, avail])

    return handle, total, {"n": opts, "o": dicts, "v": v}


def main(argv):
    cmd = argv[0] if argv else "plan"
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 0
    minv = int(argv[argv.index("--min") + 1]) if "--min" in argv else 251

    sp = sp_client()
    cur, prods = None, []
    Q = """query($c:String){products(first:100,after:$c,query:"handle:hl-*"){
      pageInfo{hasNextPage endCursor}
      edges{node{id handle variantsCount{count}}}}}"""
    while True:
        r = sp.call(Q, {"c": cur})["products"]
        prods += [e["node"] for e in r["edges"]]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]

    targets = [p for p in prods if p["variantsCount"]["count"] >= minv]
    print(f"{len(prods)} hl-* products; {len(targets)} with >= {minv} variants")

    n = 0
    for p in sorted(targets, key=lambda x: -x["variantsCount"]["count"]):
        if limit and n >= limit:
            break
        n += 1
        handle, total, matrix = build(sp, p["id"])
        blob = json.dumps(matrix, separators=(",", ":"), ensure_ascii=False)
        ok = len(blob) <= MAX_BYTES
        print(f"  {handle[:54]:56s} {total:>4} variants  {len(blob):>7,} B  "
              f"{'OK' if ok else 'TOO BIG'}  rows={len(matrix['v'])}")
        if cmd != "push":
            continue
        if not ok:
            print("     SKIPPED - would exceed the metafield limit")
            continue
        r = sp.call(MSET, {"m": [{"ownerId": p["id"], "namespace": "custom",
                                  "key": "pdp_variant_matrix", "type": "json",
                                  "value": blob}]})
        ue = r["metafieldsSet"]["userErrors"]
        print("     ", "written" if not ue else f"ERROR {ue[:2]}")


if __name__ == "__main__":
    main(sys.argv[1:])
