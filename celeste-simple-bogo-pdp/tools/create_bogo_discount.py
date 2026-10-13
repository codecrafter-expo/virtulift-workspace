"""Create the Buy 1, Get 1 Free automatic discount this PDP advertises.

WHY THIS EXISTS. The page computes the offer from the variant's own price and
compare-at, so it SHOWS $49.95 for two pairs without needing anything in the
admin. Checkout does not: without a discount it charges $99.90. This is the
other half - the one that makes the number true at the till.

SCOPE. One product. The brief's bar says "all UltraSculpt leggings", but the
collection with that name does not contain this legging, and the collection the
product's own offer_collection metafield points at is "Buy 2, Get 1 FREE" - 110
products including dresses, bras and shorts. Widening to either would discount
things whose PDP says nothing about the offer. Chosen 2026-10-13 by the owner.

COMBINATION. productDiscounts is false deliberately. "6-Pack Bundle" is an
active automatic on this exact product (min qty 6, $39.85 off) whose own
combinesWith allows product discounts, so leaving this one open would stack the
two at six pairs. With it closed Shopify applies whichever is worth more, which
at six pairs is this one. orderDiscounts is false to match how every other
automatic on this store already behaves - see the discount-combination note in
the workspace memory - rather than quietly opening a path for WELCOME15 to land
on top of a free pair.

NO CAP. usesPerOrderLimit is left unset, so four pairs give two free. That is
what "Buy 1, Get 1 Free" says. Set it to 1 if the intent is "one free pair per
order" instead.

    python tools/create_bogo_discount.py            # show the payload, write nothing
    python tools/create_bogo_discount.py --apply    # create it
    python tools/create_bogo_discount.py --status   # read back what exists
"""
import datetime
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

PRODUCT_GID = "gid://shopify/Product/7990595289139"
TITLE = "UltraSculpt Pocket Legging - Buy 1, Get 1 Free"

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ENV_CANDIDATES = [
    pathlib.Path(os.environ["CELESTE_ENV"]) if os.environ.get("CELESTE_ENV") else None,
    ROOT.parent / "Claude Code" / "halara-pipeline" / ".env",
    pathlib.Path.home() / "OneDrive" / "Desktop" / "Claude Code" / "halara-pipeline" / ".env",
]


def env():
    path = next((p for p in ENV_CANDIDATES if p and p.exists()), None)
    out = {}
    if path:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN", "SHOPIFY_API_VERSION"):
        if os.environ.get(k):
            out[k] = os.environ[k]
    if not out.get("SHOPIFY_SHOP") or not out.get("SHOPIFY_ADMIN_TOKEN"):
        raise SystemExit("no Shopify credentials (looked in %s)" % path)
    out.setdefault("SHOPIFY_API_VERSION", "2024-10")
    return out


E = env()


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (E["SHOPIFY_SHOP"], E["SHOPIFY_API_VERSION"]),
        data=body,
        headers={
            "X-Shopify-Access-Token": E["SHOPIFY_ADMIN_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as ex:
        raise SystemExit("HTTP %s: %s" % (ex.code, ex.read().decode("utf-8")[:800]))
    if out.get("errors"):
        raise SystemExit("GraphQL: " + json.dumps(out["errors"], indent=1)[:1200])
    return out["data"]


def payload():
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    return {
        "automaticBxgyDiscount": {
            "title": TITLE,
            "startsAt": now.isoformat().replace("+00:00", "Z"),
            "customerBuys": {
                "value": {"quantity": "1"},
                "items": {"products": {"productsToAdd": [PRODUCT_GID]}},
            },
            "customerGets": {
                "value": {
                    "discountOnQuantity": {
                        "quantity": "1",
                        "effect": {"percentage": 1.0},
                    }
                },
                "items": {"products": {"productsToAdd": [PRODUCT_GID]}},
            },
            "combinesWith": {
                "orderDiscounts": False,
                "productDiscounts": False,
                "shippingDiscounts": True,
            },
        }
    }


CREATE = """
mutation($automaticBxgyDiscount: DiscountAutomaticBxgyInput!) {
  discountAutomaticBxgyCreate(automaticBxgyDiscount: $automaticBxgyDiscount) {
    automaticDiscountNode { id }
    userErrors { field code message }
  }
}
"""

STATUS = """
query($id: ID!) {
  automaticDiscountNode(id: $id) {
    id
    automaticDiscount {
      ... on DiscountAutomaticBxgy {
        title status startsAt endsAt usesPerOrderLimit
        combinesWith { orderDiscounts productDiscounts shippingDiscounts }
        customerBuys {
          value { ... on DiscountQuantity { quantity } }
          items { ... on DiscountProducts { products(first: 5) { nodes { id title } } } }
        }
        customerGets {
          value {
            ... on DiscountOnQuantity {
              quantity { quantity }
              effect { ... on DiscountPercentage { percentage } }
            }
          }
          items { ... on DiscountProducts { products(first: 5) { nodes { id title } } } }
        }
      }
    }
  }
}
"""

FIND = """
{
  automaticDiscountNodes(first: 50) {
    nodes { id automaticDiscount { ... on DiscountAutomaticBxgy { title status } } }
  }
}
"""


def find_existing():
    out = []
    for n in gql(FIND)["automaticDiscountNodes"]["nodes"]:
        a = n["automaticDiscount"] or {}
        if a.get("title") == TITLE:
            out.append((n["id"], a.get("status")))
    return out


def main():
    args = sys.argv[1:]

    if "--status" in args:
        for gid, status in find_existing():
            print(gid, status)
            print(json.dumps(gql(STATUS, {"id": gid}), indent=1))
        if not find_existing():
            print("no discount titled %r on %s" % (TITLE, E["SHOPIFY_SHOP"]))
        return

    dupes = find_existing()
    if dupes:
        raise SystemExit(
            "REFUSING: a discount titled %r already exists (%s).\n"
            "Edit or delete it rather than creating a second one - two BXGY discounts on the\n"
            "same product do not replace each other, they both apply." % (TITLE, ", ".join(g for g, _ in dupes))
        )

    body = payload()
    print(json.dumps(body, indent=1))
    if "--apply" not in args:
        print("\nDRY RUN - nothing written. Re-run with --apply to create it.")
        return

    res = gql(CREATE, body)["discountAutomaticBxgyCreate"]
    if res["userErrors"]:
        raise SystemExit("userErrors: " + json.dumps(res["userErrors"], indent=1))
    gid = res["automaticDiscountNode"]["id"]
    print("\ncreated " + gid)
    print(json.dumps(gql(STATUS, {"id": gid}), indent=1))


if __name__ == "__main__":
    main()
