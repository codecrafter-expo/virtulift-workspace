"""Set every variant of the Everyday Seamless leggings demo products to one price.

Targets DRAFT products tagged gymshark-demo whose title contains "Everyday Seamless".
Backs up current prices first, updates variants, updates custom.filter_price to the matching
Gymshark price bucket, then reads everything back.

    python set_price_everyday_seamless.py                                   # dry run
    python set_price_everyday_seamless.py --apply --confirm celestelamour.com
    python set_price_everyday_seamless.py --rollback state/price_backup_<ts>.json --confirm celestelamour.com
"""
import argparse, datetime as dt, json, os, sys

import upload_gymshark_demo as U

sys.stdout.reconfigure(encoding="utf-8")
PRICE = "59.95"
Q = """query($c: String) { products(first: 50, after: $c, query: "tag:gymshark-demo AND title:*everyday* AND title:*seamless*") {
  nodes { id handle title status tags fp: metafield(namespace: "custom", key: "filter_price") { value }
          variants(first: 100) { nodes { id sku price compareAtPrice } } }
  pageInfo { hasNextPage endCursor } } }"""
M_VARIANTS = """mutation($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) { productVariants { id price } userErrors { field message } } }"""


def fetch(admin):
    out, c = [], None
    while True:
        d = admin.call(Q, {"c": c})["products"]
        out += [p for p in d["nodes"] if "everyday seamless" in p["title"].lower() and U.TAG in p["tags"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback")
    ap.add_argument("--confirm")
    args = ap.parse_args()
    admin = U.Admin(*U.load_env(U.DEFAULT_ENV))
    host = admin.call(U.Q_SHOP)["shop"]["primaryDomain"]["host"].replace("www.", "")
    if host != U.STORE:
        sys.exit(f"Connected store {host} is not {U.STORE}")
    if (args.apply or args.rollback) and args.confirm != U.STORE:
        sys.exit(f"Writes need --confirm {U.STORE}")

    if args.rollback:
        backup = json.load(open(args.rollback, encoding="utf-8"))
        for p in backup["products"]:
            vs = [{"id": v["id"], "price": v["price"], "compareAtPrice": v["compareAtPrice"]} for v in p["variants"]]
            errs = admin.call(M_VARIANTS, {"productId": p["id"], "variants": vs})["productVariantsBulkUpdate"]["userErrors"]
            if p.get("filter_price"):
                errs += admin.call(U.M_METAFIELDS_SET, {"metafields": [{"ownerId": p["id"], "namespace": "custom", "key": "filter_price",
                                   "type": "list.single_line_text_field", "value": p["filter_price"]}]})["metafieldsSet"]["userErrors"]
            print("restored" if not errs else f"ERROR {errs}", p["handle"])
        return

    buckets = U.Data().buckets
    bucket = [f"${lo} - ${hi}" for lo, hi in buckets if lo <= float(PRICE) <= hi]
    products = fetch(admin)
    if any(p["status"] != "DRAFT" for p in products):
        sys.exit("Refusing: a matching product is not DRAFT")
    for p in products:
        print(f"{p['handle']}: {len(p['variants']['nodes'])} variants {sorted({v['price'] for v in p['variants']['nodes']})} -> {PRICE}; "
              f"filter_price {p['fp'] and p['fp']['value']} -> {json.dumps(bucket)}")
    print(f"{len(products)} products, {sum(len(p['variants']['nodes']) for p in products)} variants")
    if not args.apply:
        print("Dry run. Add --apply --confirm celestelamour.com to write.")
        return

    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(U.HERE, "state", f"price_backup_{ts}.json")
    json.dump({"created": ts, "products": [{"id": p["id"], "handle": p["handle"], "filter_price": p["fp"] and p["fp"]["value"],
                                            "variants": p["variants"]["nodes"]} for p in products]},
              open(path, "w", encoding="utf-8"), indent=1)
    print("backup", path)
    for p in products:
        vs = [{"id": v["id"], "price": PRICE} for v in p["variants"]["nodes"]]
        errs = admin.call(M_VARIANTS, {"productId": p["id"], "variants": vs})["productVariantsBulkUpdate"]["userErrors"]
        errs += admin.call(U.M_METAFIELDS_SET, {"metafields": [{"ownerId": p["id"], "namespace": "custom", "key": "filter_price",
                           "type": "list.single_line_text_field", "value": json.dumps(bucket)}]})["metafieldsSet"]["userErrors"]
        print("updated" if not errs else f"ERROR {errs}", p["handle"])

    after = fetch(admin)
    bad = [(p["handle"], v["sku"], v["price"]) for p in after for v in p["variants"]["nodes"] if float(v["price"]) != float(PRICE)]
    bad += [(p["handle"], "filter_price", p["fp"] and p["fp"]["value"]) for p in after if not p["fp"] or json.loads(p["fp"]["value"]) != bucket]
    bad += [(p["handle"], "status", p["status"]) for p in after if p["status"] != "DRAFT"]
    print("READBACK", "PASS" if not bad and len(after) == len(products) else f"CHECK {bad}",
          f"{len(after)} products, {sum(len(p['variants']['nodes']) for p in after)} variants at {PRICE}")


if __name__ == "__main__":
    main()
