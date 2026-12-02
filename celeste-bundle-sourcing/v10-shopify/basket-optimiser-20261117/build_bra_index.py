"""The sports-bra rewrite's two halves: what a customer buys, and what we buy.

    python -I build_bra_index.py          # writes BRA-INDEX.json
    python -I build_bra_index.py --check  # verify the file against live Shopify

Unlike the leggings there is no optimising to do here. The bra offer is a FIXED
three-pack: the customer picks one of 13 colour trios in one of 4 sizes, and
the supplier sells exactly that trio as a single Amazon item. So there is no
basket to solve - just the right pack to buy, and it must never be bought as
three singles.

Two products are involved:

  8085767815219  the customer-facing bra, UNLISTED, one variant per COLOUR and
                 size. An order carries THREE of these lines, one per bra.
  8065744306227  the fulfilment pack, UNLISTED, tagged fixed-supplier-pack and
                 pack-quantity-3, one variant per COLOUR TRIO and size - and
                 its SKU is the supplier ASIN itself.

Resolving one to the other
--------------------------
A bra line carries `_clx_bra_pack` (the trio as a slug, "black-grey-plum-red")
and `_clx_bra_size` ("S"). Newer lines also carry `_pack_asin` outright, which
the storefront writes - #1273 has it, #1256 from eight days earlier does not.
So the index supports both: the slug+size lookup always works, and `_pack_asin`
is used as a CROSS-CHECK rather than as the only route. If the two disagree the
rewrite refuses, the same way the leggings refuse when book and optimiser
disagree, because a mismatch means one of them is describing a different pack.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "BRA-INDEX.json")

CUSTOMER_PRODUCT = "8085767815219"
PACK_PRODUCT = "8065744306227"

# The pack product spells sizes out; the order property abbreviates them.
SIZE_SLUG = {"Small": "S", "Medium": "M", "Large": "L", "X-Large": "XL"}

Q = """
query($id: ID!, $after: String) {
  product(id: $id) {
    id title handle status tags
    variants(first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes { id title sku price }
    }
  }
}
"""


def fetch(W, pid):
    after, out, head = None, [], None
    while True:
        r = W.gql(Q, {"id": "gid://shopify/Product/%s" % pid, "after": after})["product"]
        head = head or {"title": r["title"], "status": r["status"], "tags": r["tags"]}
        v = r["variants"]
        out += v["nodes"]
        if not v["pageInfo"]["hasNextPage"]:
            return head, out
        after = v["pageInfo"]["endCursor"]


def slug(s):
    """'Black+grey+plum Red' -> 'black-grey-plum-red', matching _clx_bra_pack."""
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def build():
    import watch_orders as W
    doc = {"note": "Built by build_bra_index.py from live Shopify. Do not hand-edit.",
           "customerProduct": CUSTOMER_PRODUCT, "packProduct": PACK_PRODUCT,
           "customerVariants": {}, "packs": {}, "byPackAndSize": {}}

    head, nodes = fetch(W, CUSTOMER_PRODUCT)
    doc["customerTitle"] = head["title"]
    for n in nodes:
        parts = [p.strip() for p in (n["title"] or "").split(" / ")]
        colour = parts[0] if parts else ""
        size = parts[1] if len(parts) > 1 else ""
        doc["customerVariants"][n["id"].rsplit("/", 1)[-1]] = {
            "colour": colour, "size": size, "sku": n["sku"]}
    print("customer bra %-14s %-9s %d variants" % (CUSTOMER_PRODUCT, head["status"], len(nodes)))

    head, nodes = fetch(W, PACK_PRODUCT)
    doc["packTitle"] = head["title"]
    doc["packTags"] = head["tags"]
    for n in nodes:
        parts = [p.strip() for p in (n["title"] or "").split(" / ")]
        if len(parts) != 2:
            raise SystemExit("unexpected pack variant title %r" % n["title"])
        trio, size_word = parts
        asin = (n["sku"] or "").strip()
        if not asin:
            print("   WARNING: pack variant %s has no SKU/ASIN" % n["title"])
            continue
        vid = n["id"].rsplit("/", 1)[-1]
        doc["packs"][asin] = {"variantId": vid, "trio": trio, "size": size_word,
                              "price": n["price"]}
        key = "%s|%s" % (slug(trio), SIZE_SLUG.get(size_word, size_word))
        if key in doc["byPackAndSize"]:
            raise SystemExit("two pack variants claim %s" % key)
        doc["byPackAndSize"][key] = asin
    print("pack product %-14s %-9s %d variants, %d with an ASIN"
          % (PACK_PRODUCT, head["status"], len(nodes), len(doc["packs"])))
    return doc


def write_csv(doc, path):
    """A work sheet for mapping this product in AutoDS, in the tab's own order.

    AutoDS connects one supplier product at a time, and its mapping UI has
    silently committed selections to the WRONG ROW before - 6 wrong and 10
    empty out of 30 on 2026-11-18, while reporting success throughout. So the
    mapping is done against this sheet and then READ BACK against it, never
    trusted because the UI said so.

    Note there are 52 distinct ASINs here, not 13: every size of every trio is
    its own Amazon child item.
    """
    import csv as _csv
    rows = []
    for asin, p in doc["packs"].items():
        rows.append({"ColourPack": p["trio"], "Size": p["size"], "ASIN": asin,
                     "ShopifyVariantId": p["variantId"], "SellPrice": p["price"]})
    rows.sort(key=lambda r: (r["ColourPack"], ["Small", "Medium", "Large", "X-Large"]
                             .index(r["Size"]) if r["Size"] in
                             ("Small", "Medium", "Large", "X-Large") else 9))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = _csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    return rows


def main():
    doc = build()
    if "--csv" in sys.argv:
        out = os.path.join(HERE, "BRA-AUTODS-MAPPING.csv")
        rows = write_csv(doc, out)
        print("")
        print("wrote %s  (%d variant -> ASIN rows)" % (os.path.basename(out), len(rows)))
        return 0
    if "--check" in sys.argv:
        have = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
        same = have.get("byPackAndSize") == doc["byPackAndSize"]
        print("")
        print("stored vs live: %s" % ("identical" if same else "DIFFERENT - rerun without --check"))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
    print("")
    print("wrote %s  (%d packs, %d customer variants)"
          % (os.path.basename(OUT), len(doc["packs"]), len(doc["customerVariants"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
