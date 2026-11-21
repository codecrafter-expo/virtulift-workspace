"""The customer-facing variant ids the planner must recognise, read from Shopify.

    python -I build_customer_variants.py        # writes CUSTOMER-VARIANTS.json
    python -I build_customer_variants.py --check # verify the file against live

Why this exists instead of the arithmetic it replaces
-----------------------------------------------------
order_to_basket used to derive V10's 96 variant ids from a base id and a fixed
step of 32768, in Shopify's own combo ordering. For V10 that is exact - checked,
all 96. It is exact because those variants were all created in one go.

It does NOT hold for the V3 landing page's product. V3's first 72 variants
(XS-2XL) follow the same arithmetic, but its 24 3XL/4XL variants were added
later and sit at a completely different base:

    predicted  45111679680563  Black / 7/8 Length / 3XL
    actual     45111709073459  Black / 7/8 Length / 3XL

A planner that trusted the formula would not recognise a single 3XL or 4XL V3
line. It would file them as "not one of ours, fulfil normally", rewrite nothing,
and - because these products are unmapped in AutoDS - buy nothing, silently, for
the largest sizes only. So the ids are read from the store and stored.

Both products are the SAME physical garment: identical SKUs
(hl-everyday-leggings-high-rise-full-length-side-pocket-...), identical 96-variant
option grid, same vendor. They are two landing pages over one legging, which is
why one supplier catalogue and one BASKET-BOOK serve both.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "CUSTOMER-VARIANTS.json")

# label -> (product id, handle). Add a row here when a new landing page sells
# the same legging; nothing else needs to change.
SOURCES = [
    ("V10", "8057659490355", "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"),
    ("V3",  "8021469331507", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"),
]

Q = """
query($id: ID!, $after: String) {
  product(id: $id) {
    id title handle status
    variants(first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes { id title sku }
    }
  }
}
"""


def fetch(W, pid):
    after, out, head = None, [], None
    while True:
        r = W.gql(Q, {"id": "gid://shopify/Product/%s" % pid, "after": after})["product"]
        head = head or {"title": r["title"], "handle": r["handle"], "status": r["status"]}
        v = r["variants"]
        out += v["nodes"]
        if not v["pageInfo"]["hasNextPage"]:
            return head, out
        after = v["pageInfo"]["endCursor"]


def build():
    import watch_orders as W
    doc = {"note": "Built by build_customer_variants.py from live Shopify. "
                   "Do not hand-edit; rerun the builder.",
           "products": {}, "variants": {}}
    for label, pid, handle in SOURCES:
        head, nodes = fetch(W, pid)
        doc["products"][pid] = {"label": label, "handle": handle,
                                "title": head["title"], "status": head["status"],
                                "variants": len(nodes)}
        for n in nodes:
            parts = [x.strip() for x in n["title"].split(" / ")]
            if len(parts) != 3:
                raise SystemExit("unexpected variant title %r on %s" % (n["title"], label))
            vid = n["id"].rsplit("/", 1)[-1]
            if vid in doc["variants"]:
                raise SystemExit("variant %s claimed by two products" % vid)
            doc["variants"][vid] = {"product": pid, "label": label,
                                    "colour": parts[0], "length": parts[1],
                                    "size": parts[2], "sku": n["sku"]}
        print("%-4s %-9s %-9s %d variants" % (label, pid, head["status"], len(nodes)))
    return doc


def main():
    doc = build()
    if "--check" in sys.argv:
        if not os.path.exists(OUT):
            print("no %s to check" % os.path.basename(OUT))
            return 1
        have = json.load(open(OUT, encoding="utf-8"))
        same = (have.get("variants") == doc["variants"])
        print("")
        print("stored vs live: %s" % ("identical" if same else "DIFFERENT - rerun without --check"))
        if not same:
            a, b = set(have.get("variants", {})), set(doc["variants"])
            for v in sorted(a - b)[:5]:
                print("   stored only: %s" % v)
            for v in sorted(b - a)[:5]:
                print("   live only  : %s %s" % (v, doc["variants"][v]))
        return 0 if same else 1

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
    print("")
    print("wrote %s  (%d variants across %d products)"
          % (os.path.basename(OUT), len(doc["variants"]), len(doc["products"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
