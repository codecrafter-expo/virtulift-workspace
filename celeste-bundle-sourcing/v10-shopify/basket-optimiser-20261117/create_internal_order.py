"""Create the internal fulfilment order for a customer order. Sends, when told to.

    python create_internal_order.py --order-json order-1250.json          # dry run
    python create_internal_order.py --order-json order-1250.json --send   # creates it
    python create_internal_order.py --order-name "#1251"                  # fetch live
    python create_internal_order.py --check "#1250"                       # does one exist?

This is the first module in the chain that actually writes. Everything upstream
(`resolve_basket`, `order_to_basket`, `internal_order`) is log-only by design;
the write is isolated here so there is exactly one place to audit.

What it does
------------
1. Gets the customer order, live or from a JSON file.
2. Plans the internal order with `internal_order.plan()`.
3. REFUSES unless the plan is complete. A partial internal order would ship the
   customer some of what they bought and silently drop the rest.
4. REFUSES if an internal order already exists for that customer order. This is
   the guard that matters most: a duplicate internal order means every pack is
   bought twice, and nothing in AutoDS would flag it.
5. Creates the order with receipts suppressed and exclusion tags set.
6. Tags the customer order so the pairing is visible from both sides.

Why the tags go on at creation
------------------------------
`exclude-from-reporting` has to be present on the very first internal order, not
added later, or revenue, AOV and conversion are already wrong by the time anyone
notices. Reporting filters on these tags the same way it already excludes Trybe
and test orders.

Auto Order
----------
This script does not touch AutoDS. Whether AutoDS buys from the order it creates
depends on the "Automatic orders" setting, which is OFF as of 2026-11-18. Turning
it on is a separate, deliberate decision, and it MUST happen in the same change
that unmaps 8057659490355 - otherwise AutoDS buys singles from the customer order
AND packs from this one, and every bundle is paid for twice.
"""
import argparse, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import internal_order as IO

ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
API_VERSION = "2025-10"


def load_env(path=ENV):
    cfg = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


CFG = load_env()
SHOP = CFG["SHOPIFY_SHOP"]
TOKEN = CFG["SHOPIFY_ADMIN_TOKEN"]


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, API_VERSION),
        data=body,
        headers={"Content-Type": "application/json",
                 "X-Shopify-Access-Token": TOKEN,
                 "User-Agent": "CelesteQAbot/1.0 "
                               "(+https://celestelamour.com/robots.txt)"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            out = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit("HTTP %s: %s" % (e.code, e.read().decode("utf-8")[:400]))
    if out.get("errors"):
        raise SystemExit("GraphQL errors: %s" % json.dumps(out["errors"])[:600])
    return out["data"]


ORDER_Q = """query ($q: String!) {
  orders(first: 1, query: $q) {
    nodes {
      id name email cancelledAt
      shippingAddress { firstName lastName address1 address2 city provinceCode countryCodeV2 zip phone }
      lineItems(first: 50) {
        nodes {
          quantity currentQuantity
          originalUnitPriceSet { shopMoney { amount } }
          variant { id }
          customAttributes { key value }
        }
      }
    }
  }
}"""


def fetch_order(name):
    """The customer order, reshaped into what the planner reads."""
    n = name.lstrip("#")
    nodes = gql(ORDER_Q, {"q": "name:%s" % n})["orders"]["nodes"]
    if not nodes:
        raise SystemExit("no order found matching name:%s" % n)
    o = nodes[0]
    ship = o.get("shippingAddress") or {}
    items = []
    for ln in o["lineItems"]["nodes"]:
        # currentQuantity, not quantity: on an edited order `quantity` still
        # reports what was originally bought, so a removed line would be
        # re-bought.
        qty = ln.get("currentQuantity")
        if qty is None:
            qty = ln.get("quantity") or 0
        if qty <= 0 or not ln.get("variant"):
            continue
        items.append({
            "variant_id": int(str(ln["variant"]["id"]).rsplit("/", 1)[-1]),
            "quantity": qty,
            "price": ln["originalUnitPriceSet"]["shopMoney"]["amount"],
            "properties": [{"name": a["key"], "value": a["value"]}
                           for a in (ln.get("customAttributes") or [])],
        })
    return {
        "id": int(str(o["id"]).rsplit("/", 1)[-1]),
        "name": o["name"],
        "email": o.get("email"),
        "cancelledAt": o.get("cancelledAt"),
        "shipping_address": {
            "firstName": ship.get("firstName"), "lastName": ship.get("lastName"),
            "address1": ship.get("address1"), "address2": ship.get("address2"),
            "city": ship.get("city"), "provinceCode": ship.get("provinceCode"),
            "countryCode": ship.get("countryCodeV2"), "zip": ship.get("zip"),
            "phone": ship.get("phone"),
        },
        "line_items": items,
    }


def existing_internal_order(source_name):
    """The guard. A second internal order means buying every pack twice."""
    tag = "for-order-%s" % source_name
    q = 'tag:"%s"' % tag
    nodes = gql("""query ($q: String!) {
      orders(first: 5, query: $q) { nodes { id name createdAt tags } }
    }""", {"q": q})["orders"]["nodes"]
    return nodes


CREATE = """mutation CreateInternalOrder($order: OrderCreateOrderInput!, $options: OrderCreateOptionsInput) {
  orderCreate(order: $order, options: $options) {
    order {
      id name tags note displayFinancialStatus
      totalPriceSet { shopMoney { amount } }
      lineItems(first: 20) { nodes { title sku quantity variant { id } } }
    }
    userErrors { field message }
  }
}"""

TAG_SOURCE = """mutation ($id: ID!, $tags: [String!]!) {
  tagsAdd(id: $id, tags: $tags) { userErrors { field message } }
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order-json")
    ap.add_argument("--order-name")
    ap.add_argument("--check")
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--extra-tag", action="append", default=[])
    a = ap.parse_args()

    if a.check:
        found = existing_internal_order(a.check)
        if found:
            print("%d internal order(s) already exist for %s:" % (len(found), a.check))
            for f in found:
                print("   %s  %s" % (f["name"], f["createdAt"]))
        else:
            print("no internal order exists for %s" % a.check)
        return 0

    if a.order_json:
        order = json.load(open(a.order_json, encoding="utf-8"))
    elif a.order_name:
        order = fetch_order(a.order_name)
        if order.get("cancelledAt"):
            print("NOTE: source order %s is CANCELLED (%s)."
                  % (order["name"], order["cancelledAt"]))
    else:
        print(__doc__)
        return 1

    p = IO.plan(order)
    print("source order   : %s" % p["sourceOrder"])
    print("basket cost    : $%.2f   saving $%.2f" % (p["costUSD"], p["savingUSD"]))
    print("plan           : %s" % ("COMPLETE" if p["complete"] else "INCOMPLETE"))
    print("")
    for ln in p["lines"]:
        print("   %dx  %-24s %-24s %s"
              % (ln["quantity"], ln["_item"], ln["_sku"], ln["_asin"]))
    print("")

    if not p["complete"]:
        print("REFUSING: plan is incomplete. Unroutable:")
        for u in p["unroutable"]:
            print("   %dx %-24s %-12s %s" % (u["qty"], u["item"], u["asin"], u["reason"]))
        return 1

    source_name = p["sourceOrder"] or order.get("name") or "?"
    found = existing_internal_order(source_name)
    if found:
        print("REFUSING: an internal order already exists for %s:" % source_name)
        for f in found:
            print("   %s  %s" % (f["name"], f["createdAt"]))
        print("")
        print("   Creating a second one would buy every pack twice.")
        return 1

    variables = p["variables"]
    for t in a.extra_tag:
        if t not in variables["order"]["tags"]:
            variables["order"]["tags"].append(t)

    if not a.send:
        print("DRY RUN - nothing sent. Re-run with --send to create it.")
        print("")
        print(json.dumps(variables, indent=1))
        return 0

    d = gql(CREATE, variables)
    res = d["orderCreate"]
    if res.get("userErrors"):
        print("REFUSED by Shopify:")
        for e in res["userErrors"]:
            print("   %s: %s" % (e.get("field"), e.get("message")))
        return 1

    o = res["order"]
    print("CREATED %s  (%s)" % (o["name"], o["id"]))
    print("   financial : %s" % o["displayFinancialStatus"])
    print("   total     : $%s" % o["totalPriceSet"]["shopMoney"]["amount"])
    print("   tags      : %s" % ", ".join(o["tags"]))
    print("   lines:")
    for ln in o["lineItems"]["nodes"]:
        print("      %dx %-34s %s" % (ln["quantity"], ln["sku"], ln["title"][:40]))

    src_gid = "gid://shopify/Order/%s" % order.get("id")
    if order.get("id"):
        t = gql(TAG_SOURCE, {"id": src_gid, "tags": p["customerOrderTags"]})
        errs = t["tagsAdd"]["userErrors"]
        print("")
        print("   source order tagged: %s"
              % (", ".join(p["customerOrderTags"]) if not errs else "FAILED %s" % errs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
