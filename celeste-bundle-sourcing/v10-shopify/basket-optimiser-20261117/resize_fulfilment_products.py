"""Put the CUSTOMER's size on the fulfilment products, not the supplier's band.

    python resize_fulfilment_products.py                  # dry run + worksheet
    python resize_fulfilment_products.py --send
    python resize_fulfilment_products.py --only mirror --send

Owner's direction, 2026-11-19
-----------------------------
    "even if customer receives smaller size make sure that 3XL doesn't say it
     mapped to XX-Large it should look like it is mapped to 3XL but when
     fulfilled with autods we map 3XL ... to 2xl amazon asin"

That is exactly what the live V10 product already does. Its Size option reads
XS, S, M, L, XL, 2XL, 3XL, 4XL - the customer's sizes - and the ASIN behind each
variant is whatever actually ships. The fulfilment products still read
"Small-Medium" and "XX-Large", so this brings them into line.

The label is the sale. The ASIN is the supply. They are allowed to differ, and
the place that difference is recorded is the worksheet this writes, not the
customer's receipt.

Where the two actually differ
-----------------------------
Less often than it first looks. Black and Hot Fudge carry a real 3X-Large and
4X-Large band, so their 3XL and 4XL variants map to genuine 3XL/4XL ASINs - no
substitution at all. The substitution is confined to colours the supplier does
not make above XX-Large:

    Volcanic Ash 3XL -> B0CBS4LKXJ (XX-Large)
    Carbon       3XL -> the XX-Large band
    Evening Red  3XL and 4XL -> the XX-Large band
    Grass Grey Green likewise

so `#1250`'s `CLX-V10-S1-VA-2XL` line, which should have read 3XL, is a real
case and not a hypothetical one.

How it avoids pointless AutoDS work
-----------------------------------
Every existing variant already carries an AutoDS mapping that cost someone a
click each. A band variant serves several customer sizes, so instead of deleting
it this **relabels it to the first customer size it serves** and creates
variants only for the rest. Reusing beats recreating: a relabelled variant keeps
its id and therefore its mapping.

The new variants are the only ones needing AutoDS work, and
`AUTODS-MAPPING-WORKSHEET.csv` lists exactly which ASIN each one takes, so the
job is mechanical and can be checked by reading back rather than by trusting the
UI - which has silently committed selections to the wrong row before.
"""
import argparse, csv, json, os, sys, urllib.error, urllib.request
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
from fix_fulfilment_products import (gql, mix_label, pack_index, PRODUCTS,
                                     PRODUCT_Q, HERE)

SIZES = ["XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL"]
WORKSHEET = os.path.join(HERE, "AUTODS-MAPPING-WORKSHEET.csv")


def used_pairs():
    """(ASIN, ordered size) combinations that BASKET-BOOK actually reaches.

    The full cross-product of every mix against all eight sizes is 248 variants,
    but the optimiser never selects most of them: a mix is only ever chosen at
    the sizes where it is the cheapest cover. Creating the unreachable ones
    would be 62 extra variants, each costing a hand-mapping in AutoDS for a
    combination no order can produce. So creation is restricted to what the
    book can actually ask for.
    """
    import re
    out = set()
    with open(os.path.join(HERE, "BASKET-BOOK.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for part in r["Basket"].split("|"):
                m = re.match(r"\s*(\d+)x\s+(.+?)\s+\[([A-Z0-9]+)\]\s*$", part)
                if m:
                    out.add((m.group(3), r["Size"]))
    return out


USED = used_pairs()

OPTION_UPDATE = """mutation ($productId: ID!, $option: OptionUpdateInput!,
                            $add: [OptionValueCreateInput!], $update: [OptionValueUpdateInput!]) {
  productOptionUpdate(productId: $productId, option: $option,
                      optionValuesToAdd: $add, optionValuesToUpdate: $update) {
    product { id options { name values } }
    userErrors { field message }
  }
}"""

VARIANTS_CREATE = """mutation ($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkCreate(productId: $productId, variants: $variants,
                            strategy: REMOVE_STANDALONE_VARIANT) {
    productVariants { id sku title }
    userErrors { field message }
  }
}"""

VARIANTS_UPDATE = """mutation ($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id sku title }
    userErrors { field message }
  }
}"""


def bands_for(key, colour_or_mix):
    """band -> asin for one colour (mirror) or one pack mix."""
    if key == "mirror":
        return {b: v[0] for b, v in C.SINGLES[colour_or_mix].items()}
    for entry in getattr(C, PRODUCTS[key]["packs"]):
        if entry[1] == colour_or_mix:
            bysize = next(f for f in reversed(entry) if isinstance(f, dict))
            return {b: (v[0] if isinstance(v, (tuple, list)) else v)
                    for b, v in bysize.items()}
    return {}


def asin_for(key, colour_or_mix, size):
    """The ASIN that actually ships for this sale, via the owner's cascade."""
    bands = bands_for(key, colour_or_mix)
    usable = {b for b, a in bands.items() if a not in C.UNAVAILABLE}
    band = C.cascade(usable, size)
    return (bands.get(band), band) if band else (None, None)


def sku_for(key, colour_or_mix, size):
    short = {"Black": "BK", "Hot Fudge": "HF", "Volcanic Ash": "VA",
             "Carbon": "CB", "Evening Red": "ER", "Grass Grey Green": "GG"}
    if key == "mirror":
        return "CLX-V10-S1-%s-%s" % (short[colour_or_mix], size)
    n = len(colour_or_mix)
    tag = "".join(short[c] for c in OrderedDict.fromkeys(colour_or_mix))
    return "CLX-V10-P%d-%s-%s" % (n, tag, size)


def plan_product(key):
    spec = PRODUCTS[key]
    gid = "gid://shopify/Product/%s" % spec["id"]
    p = gql(PRODUCT_Q, {"id": gid})["product"]

    # colour-option value -> the Celeste mix (or colour) it represents
    groups = OrderedDict()
    if spec["packs"]:
        idx = pack_index(spec["packs"])
        with open(os.path.join(HERE, "PACK-ASIN-TO-VARIANT.json"), encoding="utf-8") as fh:
            pack_map = json.load(fh)
        vid_to_asin = {v["variantId"].rsplit("/", 1)[-1]: a for a, v in pack_map.items()}
        for v in p["variants"]["nodes"]:
            asin = vid_to_asin.get(v["id"].rsplit("/", 1)[-1])
            if asin and asin in idx:
                col = next(o["value"] for o in v["selectedOptions"] if o["name"] == "Color")
                groups.setdefault(col, idx[asin][1])
    else:
        for v in p["variants"]["nodes"]:
            col = next(o["value"] for o in v["selectedOptions"] if o["name"] == "Color")
            if col in C.SINGLES:
                groups.setdefault(col, col)

    # existing variants keyed by (colour value, current size value)
    existing = {}
    for v in p["variants"]["nodes"]:
        col = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
        sz = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Size"), None)
        existing[(col, sz)] = v

    relabel, create, rows = [], [], []
    for colvalue, mix in groups.items():
        # which customer sizes land on each band, in SIZES order
        by_band = OrderedDict()
        for size in SIZES:
            asin, band = asin_for(key, mix, size)
            if asin:
                by_band.setdefault(band, []).append((size, asin))
        for band, sizes in by_band.items():
            # Match by band ONLY while the band value still exists. After a run
            # the sizes read XS/L/2XL..., so a second run must not mistake an
            # already-correct variant for a missing one and create a duplicate.
            have = existing.get((colvalue, band))
            # EVERY size the supplier can cover, not just the ones BASKET-BOOK
            # currently reaches.
            #
            # An earlier version created only reachable (ASIN, size) pairs, to
            # save AutoDS mappings. That left the 4 Pair product with no 3XL and
            # no 4XL at all, because the optimiser happens never to route a 3XL
            # order to a four-pack today. "Happens never to" is not "cannot":
            # change a price in catalog.py and it would, and the rewrite would
            # then hit a variant that does not exist, mid-order. A size the
            # supplier can cover gets a variant.
            wanted = list(sizes)
            first = True
            for size, asin in wanted:
                sku = sku_for(key, mix, size)
                shipped = band
                if existing.get((colvalue, size)):
                    first = False          # already carries the customer size
                    rows.append([spec["id"], key, colvalue, size, sku, asin, shipped,
                                 "already correct",
                                 existing[(colvalue, size)]["id"].rsplit("/", 1)[-1]])
                elif first and have:
                    relabel.append({"id": have["id"], "size": size, "sku": sku,
                                    "was": band, "colour": colvalue, "asin": asin})
                    rows.append([spec["id"], key, colvalue, size, sku, asin, shipped,
                                 "relabel", have["id"].rsplit("/", 1)[-1]])
                    first = False
                elif not existing.get((colvalue, size)):
                    create.append({"colour": colvalue, "size": size, "sku": sku,
                                   "asin": asin, "shipped": shipped})
                    rows.append([spec["id"], key, colvalue, size, sku, asin, shipped,
                                 "CREATE - needs AutoDS mapping", ""])
    return p, gid, relabel, create, rows


def apply_product(key, p, gid, relabel, create):
    opt = next((o for o in p["options"] if o["name"] == "Size"), None)
    if not opt:
        print("   no Size option - skipped")
        return
    vq = gql("""query ($id: ID!) { product(id: $id) {
             options { id name optionValues { id name } } } }""", {"id": gid})
    oo = next(o for o in vq["product"]["options"] if o["name"] == "Size")

    # rename the band values that are being reused, add the genuinely new sizes
    want_rename = {r["was"]: r["size"] for r in relabel}
    updates = [{"id": ov["id"], "name": want_rename[ov["name"]]}
               for ov in oo["optionValues"]
               if ov["name"] in want_rename and want_rename[ov["name"]] != ov["name"]]
    have_after = {want_rename.get(ov["name"], ov["name"]) for ov in oo["optionValues"]}
    adds = [{"name": s} for s in SIZES
            if s in {c["size"] for c in create} and s not in have_after]
    if updates or adds:
        r = gql(OPTION_UPDATE, {"productId": gid, "option": {"id": oo["id"]},
                                "update": updates or None, "add": adds or None})
        e = r["productOptionUpdate"]["userErrors"]
        print("   sizes      : %d renamed, %d added%s"
              % (len(updates), len(adds), "" if not e else "  FAILED %s" % e))
        if e:
            return

    if relabel:
        batch = [{"id": r["id"], "inventoryItem": {"sku": r["sku"]}} for r in relabel]
        for i in range(0, len(batch), 50):
            res = gql(VARIANTS_UPDATE, {"productId": gid, "variants": batch[i:i + 50]})
            e = res["productVariantsBulkUpdate"]["userErrors"]
            if e:
                print("   skus       : FAILED %s" % json.dumps(e)[:300])
                break
        else:
            print("   relabelled : %d kept their id and their AutoDS mapping" % len(relabel))

    if create:
        batch = [{"optionValues": [{"optionName": "Color", "name": c["colour"]},
                                   {"optionName": "Size", "name": c["size"]}],
                  "inventoryItem": {"sku": c["sku"], "tracked": False},
                  "price": "64.95",
                  "inventoryPolicy": "CONTINUE"} for c in create]
        made = 0
        for i in range(0, len(batch), 50):
            res = gql(VARIANTS_CREATE, {"productId": gid, "variants": batch[i:i + 50]})
            e = res["productVariantsBulkCreate"]["userErrors"]
            if e:
                print("   created    : FAILED %s" % json.dumps(e)[:400])
                break
            made += len(res["productVariantsBulkCreate"]["productVariants"])
        print("   created    : %d new variants - EACH NEEDS AN AUTODS MAPPING" % made)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--only", choices=sorted(PRODUCTS))
    a = ap.parse_args()
    keys = [a.only] if a.only else ["mirror", "pack2", "pack3", "pack4", "pack6"]

    allrows, tot_r, tot_c = [], 0, 0
    for k in keys:
        p, gid, relabel, create, rows = plan_product(k)
        allrows += rows
        tot_r += len(relabel)
        tot_c += len(create)
        print("=" * 74)
        print("%-7s %-46s" % (k, p["title"][:46]))
        print("   target     : %d variants" % (len(relabel) + len(create)))
        print("   relabel    : %d existing (mapping preserved)" % len(relabel))
        print("   create     : %d new (need AutoDS mapping)" % len(create))
        subs = [r for r in rows if r[3] != r[6] and r[6] in ("XX-Large", "3X-Large")
                and r[3] in ("3XL", "4XL")]
        if subs:
            print("   substituted: %d variants ship a smaller band than they say" % len(subs))
        if a.send:
            apply_product(k, p, gid, relabel, create)

    with open(WORKSHEET, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ProductId", "Product", "Colour", "SizeShown", "SKU",
                    "ASIN", "BandShipped", "Action", "ExistingVariantId"])
        w.writerows(allrows)

    print("=" * 74)
    print("total: %d relabelled, %d to create" % (tot_r, tot_c))
    print("worksheet -> %s" % WORKSHEET)
    if not a.send:
        print("Dry run. Re-run with --send to apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
