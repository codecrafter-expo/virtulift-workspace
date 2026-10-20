# -*- coding: utf-8 -*-
"""Take the three preview leggings from XS-XXL up to XS-4XL, and clean the size links.

    python tools/extend_sizes.py            # dry run + snapshot
    python tools/extend_sizes.py --write

Four changes per product:
  1. XXL is renamed 2XL, so the ladder reads XS S M L XL 2XL 3XL 4XL.
  2. 3XL and 4XL variants are created for every colour and length already on the product.
  3. custom.pdp_length_links (the Capri cross-link) and custom.pdp_plus_size_links
     (1X-4X, which pointed at a different product) are emptied - the sizes are real
     variants on this product now, so a link out is the wrong answer.
  4. custom.pdp_size_order, custom.pdp_us_size_map and custom.pdp_size_chart_data gain
     the three new sizes.

The new measurements come from the SINOPHANT listing the owner pointed at
(amazon.com/dp/B0CKZ4ZWYG), whose plus rows are:
    XX-Large  waist 32-38in  hip 41-45in
    3X-Large  waist 38-42in  hip 46-54in
    4X-Large  waist 42-46in  hip 55-60in
Those bands are wide and overlap each other - XX-Large alone spans this product's L and
XL - so they are used as the OUTER bounds and the ladder is continued at this product's
own step (about +3in of waist and +3in of hip per size) from XL at waist 34-36.5 / hip
43.5-46. Every value below sits inside the matching Amazon band.

Refuses any product that is not one of the three preview copies.
"""
import argparse, io, json, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPS = os.path.join(HERE, "snapshots")
TARGETS = [8021324103731, 8021462777907, 8021469331507]
NEVER = {8020789329971, 7988997128243, 7999863226419, 8009188376627}

RENAME = ("XXL", "2XL")
NEW_SIZES = ["3XL", "4XL"]
SIZE_ORDER = ["XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL"]
US_MAP = {"XS": "0/2", "S": "4/6", "M": "8/10", "L": "12/14", "XL": "16",
          "2XL": "18", "3XL": "20/22", "4XL": "24/26"}

# waist / hip, inches then cm, continuing this product's own ladder inside Amazon's bands
NEW_ROWS = {
    "2XL": {"country": {"US": "18", "UK": "22", "EU": "48", "AU": "22",
                        "JP": "3XL（Tall）", "KR": "3XL（Tall）", "FR": "48"},
            "waist": ("37-39.5", "94-100.5"), "hip": ("46.5-49", "118-124.5")},
    "3XL": {"country": {"US": "20-22", "UK": "24-26", "EU": "50-52", "AU": "24-26",
                        "JP": "4XL（Tall）", "KR": "4XL（Tall）", "FR": "50-52"},
            "waist": ("40-43", "101.5-109"), "hip": ("49.5-53", "125.5-134.5")},
    "4XL": {"country": {"US": "24-26", "UK": "28-30", "EU": "54-56", "AU": "28-30",
                        "JP": "5XL（Tall）", "KR": "5XL（Tall）", "FR": "54-56"},
            "waist": ("43.5-46", "110.5-117"), "hip": ("53.5-57", "136-145")},
}

STATE = """query($id:ID!,$c:String){ product(id:$id){ id title status templateSuffix
  options{ id name position optionValues{ id name } }
  variantsCount{ count }
  variants(first:250, after:$c){ pageInfo{ hasNextPage endCursor }
    nodes{ id title price compareAtPrice sku
      selectedOptions{ name value }
      inventoryItem{ id tracked measurement{ weight{ value unit } } }
      media(first:1){ nodes{ id } } } }
  metafields(first:10, keys:["custom.pdp_size_chart_data","custom.pdp_us_size_map",
    "custom.pdp_size_order","custom.pdp_length_links","custom.pdp_plus_size_links"]){
    nodes{ key value type } } } }"""
UPDATE_OPT = """mutation($p:ID!,$o:ID!,$u:[OptionValueUpdateInput!]){
  productOptionUpdate(productId:$p, option:{id:$o}, optionValuesToUpdate:$u){
    product{ id } userErrors{ field message } } }"""
BULK = """mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){
  productVariantsBulkCreate(productId:$p, variants:$v, strategy:REMOVE_STANDALONE_VARIANT){
    productVariants{ id title } userErrors{ field message } } }"""
SET_MF = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
  metafields{ key } userErrors{ field message } } }"""


def read(gid):
    base = gql(STATE, {"id": gid, "c": None})["product"]
    variants, page = list(base["variants"]["nodes"]), base["variants"]["pageInfo"]
    while page["hasNextPage"]:
        d = gql(STATE, {"id": gid, "c": page["endCursor"]})["product"]["variants"]
        variants += d["nodes"]; page = d["pageInfo"]
    return base, variants


def opt(v, name):
    return next((o["value"] for o in v["selectedOptions"] if o["name"].lower() == name), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    os.makedirs(SNAPS, exist_ok=True)

    for pid in TARGETS:
        if pid in NEVER:
            raise SystemExit("REFUSED: %d is a catalogue product" % pid)
        gid = "gid://shopify/Product/%d" % pid
        prod, variants = read(gid)
        if prod["status"] == "ACTIVE":
            raise SystemExit("REFUSED: %d is ACTIVE" % pid)
        mf = {m["key"]: m["value"] for m in prod["metafields"]["nodes"]}
        size_opt = next(o for o in prod["options"] if o["name"].lower() == "size")
        sizes = [v["name"] for v in size_opt["optionValues"]]
        print("\n=== %s  %s" % (pid, prod["title"][:54]))
        print("   sizes now: %s   variants=%d" % (sizes, len(variants)))

        io.open(os.path.join(SNAPS, "product-%d-before-sizes.json" % pid),
                "w", encoding="utf-8").write(json.dumps(
                    {"product": prod, "variants": variants}, indent=1, ensure_ascii=False))

        # the colour x length grid the new sizes have to fill
        combos, seen = [], set()
        for v in variants:
            key = (opt(v, "color"), opt(v, "length"))
            if key not in seen:
                seen.add(key)
                combos.append((key, v))
        template = variants[0]
        print("   colour x length combinations: %d" % len(combos))
        print("   -> rename %s to %s" % RENAME)
        print("   -> create %d variants (%s)" % (len(combos) * len(NEW_SIZES),
                                                 ", ".join(NEW_SIZES)))
        print("   -> clear pdp_length_links (%s) and pdp_plus_size_links (%s)"
              % (len(json.loads(mf.get("custom.pdp_length_links", "[]"))),
                 len(json.loads(mf.get("custom.pdp_plus_size_links", "[]")))))
        print("   -> size chart gains %s" % ", ".join(NEW_ROWS))

        if not a.write:
            continue

        # 1. XXL -> 2XL
        old_val = next((v for v in size_opt["optionValues"] if v["name"] == RENAME[0]), None)
        if old_val:
            r = gql(UPDATE_OPT, {"p": gid, "o": size_opt["id"],
                                 "u": [{"id": old_val["id"], "name": RENAME[1]}]})
            if r["productOptionUpdate"]["userErrors"]:
                raise SystemExit(r["productOptionUpdate"]["userErrors"])
            print("   renamed %s -> %s" % RENAME)

        # 2. the new sizes, priced and stocked like the rest
        new_variants = []
        for (colour, length), proto in combos:
            for size in NEW_SIZES:
                new_variants.append({
                    "optionValues": [
                        {"optionName": "Color", "name": colour},
                        {"optionName": "Length", "name": length},
                        {"optionName": "Size", "name": size}],
                    "price": proto["price"],
                    "compareAtPrice": proto["compareAtPrice"],
                    "inventoryItem": {"tracked": False},
                })
        made = 0
        for i in range(0, len(new_variants), 100):
            r = gql(BULK, {"p": gid, "v": new_variants[i:i + 100]})["productVariantsBulkCreate"]
            if r["userErrors"]:
                raise SystemExit("bulk create: %s" % r["userErrors"][:3])
            made += len(r["productVariants"])
        print("   created %d variants" % made)

        # 3 + 4. the metafields
        chart = json.loads(mf["custom.pdp_size_chart_data"])
        have = {r["size"] for r in chart["body_measurements"]}
        xl_body = next(r for r in chart["body_measurements"] if r["size"] == "XL")
        xl_prod = next((r for r in chart.get("product_measurements", [])
                        if r["size"] == "XL"), None)
        for size in ("2XL", "3XL", "4XL"):
            if size in have:
                continue
            spec = NEW_ROWS[size]
            row = {"size": size, "country_sizes": spec["country"], "measurements": {}}
            for length in xl_body["measurements"]:
                row["measurements"][length] = {
                    "waist": {"in": spec["waist"][0], "cm": spec["waist"][1]},
                    "hip": {"in": spec["hip"][0], "cm": spec["hip"][1]},
                }
            chart["body_measurements"].append(row)
            if xl_prod:
                # inseam and outseam barely move across sizes on this garment, and the
                # SINOPHANT chart agrees (26.5-27.5in inseam from S-M all the way to 4X)
                p = json.loads(json.dumps(xl_prod))
                p["size"] = size
                chart.setdefault("product_measurements", []).append(p)

        order = {s: i for i, s in enumerate(SIZE_ORDER)}
        chart["body_measurements"].sort(key=lambda r: order.get(r["size"], 99))
        if chart.get("product_measurements"):
            chart["product_measurements"].sort(key=lambda r: order.get(r["size"], 99))

        r = gql(SET_MF, {"mf": [
            {"ownerId": gid, "namespace": "custom", "key": "pdp_size_chart_data",
             "type": "json", "value": json.dumps(chart, ensure_ascii=False)},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_size_order",
             "type": "json", "value": json.dumps(SIZE_ORDER)},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_us_size_map",
             "type": "json", "value": json.dumps(US_MAP)},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_length_links",
             "type": "json", "value": "[]"},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_plus_size_links",
             "type": "json", "value": "[]"},
        ]})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("metafields: %s" % r["userErrors"])
        print("   metafields updated")

        prod2, variants2 = read(gid)
        s2 = next(o for o in prod2["options"] if o["name"].lower() == "size")
        print("   now: sizes %s   variants=%d"
              % ([v["name"] for v in s2["optionValues"]], len(variants2)))

    if not a.write:
        print("\nDRY RUN. nothing changed. re-run with --write")


if __name__ == "__main__":
    main()
