"""Make every fulfilment variant look identical to the ones that already work.

    python fix_variant_stock_and_skus.py            # dry run
    python fix_variant_stock_and_skus.py --send

Two defects this repairs, both introduced by the size rebuild and both found by
reading AutoDS back rather than by trusting the scripts that made them.

1. The created variants read OUT OF STOCK in AutoDS
-----------------------------------------------------
27 of the mirror's 48 showed OUT OF STOCK the moment AutoDS re-imported it, and
they were exactly the 27 that were created rather than relabelled. In Shopify
they are `tracked: false, quantity: 0`, while every variant that works is
`tracked: true, quantity: 10`. `availableForSale` is true for both because the
policy is CONTINUE, so Shopify would happily sell them - but AutoDS reads the
quantity, and an out-of-stock line is one it may refuse to buy.

The fix is not to invent a better configuration. It is to make the new variants
byte-identical to the ones already proven to work: tracked, CONTINUE, quantity
10 at the shop's location.

2. The relabelled variants kept their supplier-band SKU
--------------------------------------------------------
`CLX-V10-S1-BK-SM` is titled "Black / XS". `CLX-V10-S1-BK-LXL` is titled
"Black / L". The relabel step renamed the option value but its SKU update failed
on the first run (`sku` is not a field on ProductVariantsBulkInput; it lives on
inventoryItem), and the second run classified those variants "already correct"
and never retried. So the SKUs still say Small-Medium and Large-X-Large.

Nothing functional depends on them - the rewrite joins on variant id - but the
SKU is what a human reads on the order and what any readback keys on, and a SKU
that disagrees with its own title is how a wrong row gets believed later.
"""
import argparse, json, os, sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
from fix_fulfilment_products import gql, mix_label, PRODUCTS
from resize_fulfilment_products import sku_for

TARGET_QTY = 10

PRODUCT_Q = """query ($id: ID!) {
  product(id: $id) {
    id title
    variants(first: 250) {
      nodes {
        id title sku
        inventoryPolicy inventoryQuantity
        inventoryItem { id tracked }
        selectedOptions { name value }
      }
    }
  }
}"""

LOCATIONS = """query { locations(first: 5) { nodes { id name isActive } } }"""

VARIANTS_UPDATE = """mutation ($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id }
    userErrors { field message }
  }
}"""

SET_QTY = """mutation ($input: InventorySetQuantitiesInput!) {
  inventorySetQuantities(input: $input) {
    inventoryAdjustmentGroup { createdAt }
    userErrors { field message }
  }
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args()

    loc = next(l for l in gql(LOCATIONS)["locations"]["nodes"] if l["isActive"])
    print("location: %s (%s)\n" % (loc["name"], loc["id"]))

    grand_sku, grand_stock = 0, 0
    for key in ("mirror", "pack2", "pack3", "pack4", "pack6"):
        spec = PRODUCTS[key]
        gid = "gid://shopify/Product/%s" % spec["id"]
        p = gql(PRODUCT_Q, {"id": gid})["product"]

        if spec["packs"]:
            label_to_mix = {mix_label(e[1]): e[1] for e in getattr(C, spec["packs"])}
        else:
            label_to_mix = {c: c for c in C.SINGLES}

        sku_fix, stock_fix, qty_items = [], [], []
        for v in p["variants"]["nodes"]:
            col = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
            size = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Size"), None)
            mix = label_to_mix.get(col)
            if mix is None or size is None:
                continue
            want_sku = sku_for(key, mix, size)
            have_sku = v.get("sku") or ""
            if have_sku != want_sku:
                sku_fix.append({"id": v["id"], "inventoryItem": {"sku": want_sku}})
            item = v.get("inventoryItem") or {}
            if not item.get("tracked") or (v.get("inventoryQuantity") or 0) < 1:
                stock_fix.append({"id": v["id"],
                                  "inventoryItem": {"tracked": True},
                                  "inventoryPolicy": "CONTINUE"})
                if item.get("id"):
                    qty_items.append(item["id"])

        print("%-7s %3d variants   sku to fix %3d   stock to fix %3d"
              % (key, len(p["variants"]["nodes"]), len(sku_fix), len(stock_fix)))
        grand_sku += len(sku_fix)
        grand_stock += len(stock_fix)
        if not a.send:
            continue

        for batch in (sku_fix, stock_fix):
            for i in range(0, len(batch), 50):
                r = gql(VARIANTS_UPDATE, {"productId": gid, "variants": batch[i:i + 50]})
                e = r["productVariantsBulkUpdate"]["userErrors"]
                if e:
                    print("   FAILED %s" % json.dumps(e)[:300])
                    break

        # tracked must be true BEFORE a quantity can be set, so this runs after.
        for i in range(0, len(qty_items), 100):
            chunk = qty_items[i:i + 100]
            r = gql(SET_QTY, {"input": {
                "name": "available", "reason": "correction",
                "ignoreCompareQuantity": True,
                "quantities": [{"inventoryItemId": iid, "locationId": loc["id"],
                                "quantity": TARGET_QTY} for iid in chunk]}})
            e = r["inventorySetQuantities"]["userErrors"]
            if e:
                print("   QTY FAILED %s" % json.dumps(e)[:300])
                break
        if qty_items:
            print("          set %d items to qty %d" % (len(qty_items), TARGET_QTY))

    print("")
    print("total: %d SKUs, %d stock states" % (grand_sku, grand_stock))
    if not a.send:
        print("Dry run. Re-run with --send.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
