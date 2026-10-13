"""Put every Twist Tank variant on the brief's price.

    python tools/tank_pricing.py            # dry run: what is off and by how much
    python tools/tank_pricing.py --apply    # set the outliers to 19.95 / 23.95

The brief fixes these two numbers by arithmetic, not taste. Page 6: "one tap
adds the matching Sculpt Twist Crop Tank for $19.95". Page 7: "Savings go from
$69.95 to $73.95 and the total from $49.95 to $69.90". Both only hold at
19.95 with a 23.95 compare-at:

    49.95 + 19.95 = 69.90      the total the brief states
    69.95 +  4.00 = 73.95      the saving, where 4.00 = 23.95 - 19.95

A variant priced anywhere else makes the bag contradict the page that sent the
shopper to it. This writes to the LIVE product, so it needs --apply.
"""
import json
import os
import pathlib
import sys
import urllib.request
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
HANDLE = "ultrasculpt-twist-tank"
PRICE = "19.95"
COMPARE = "23.95"

ENV_CANDIDATES = [
    pathlib.Path(os.environ["CELESTE_ENV"]) if os.environ.get("CELESTE_ENV") else None,
    ROOT.parent / "Claude Code" / "halara-pipeline" / ".env",
    pathlib.Path.home() / "OneDrive" / "Desktop" / "Claude Code" / "halara-pipeline" / ".env",
]
ENV = next((p for p in ENV_CANDIDATES if p and p.exists()), ENV_CANDIDATES[1])
UA = "CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"

E = {}
if ENV.exists():
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            E[k.strip()] = v.strip().strip('"').strip("'")
for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN"):
    if os.environ.get(k):
        E[k] = os.environ[k]
if not E.get("SHOPIFY_SHOP") or not E.get("SHOPIFY_ADMIN_TOKEN"):
    raise SystemExit("missing SHOPIFY_SHOP / SHOPIFY_ADMIN_TOKEN (looked in %s)" % ENV)


def gql(query, variables=None):
    req = urllib.request.Request(
        "https://%s/admin/api/2024-10/graphql.json" % E["SHOPIFY_SHOP"],
        data=json.dumps({"query": query, "variables": variables or {}}).encode("utf-8"),
        headers={"X-Shopify-Access-Token": E["SHOPIFY_ADMIN_TOKEN"],
                 "Content-Type": "application/json", "User-Agent": UA})
    d = json.loads(urllib.request.urlopen(req, timeout=120).read())
    if d.get("errors"):
        raise SystemExit("GraphQL: %s" % json.dumps(d["errors"])[:600])
    return d["data"]


FETCH = """query($h:String!,$c:String){productByHandle(handle:$h){
  id title
  variants(first:250,after:$c){pageInfo{hasNextPage endCursor}
    nodes{id title price compareAtPrice}}}}"""


def load():
    cur, vs, prod = None, [], None
    while True:
        p = gql(FETCH, {"h": HANDLE, "c": cur})["productByHandle"]
        if not p:
            raise SystemExit("product %s not found" % HANDLE)
        prod = prod or p
        vs.extend(p["variants"]["nodes"])
        if not p["variants"]["pageInfo"]["hasNextPage"]:
            break
        cur = p["variants"]["pageInfo"]["endCursor"]
    return prod, vs


def main():
    apply = "--apply" in sys.argv[1:]
    prod, vs = load()
    print("%s  -  %d variants" % (prod["title"], len(vs)))
    for k, n in Counter((v["price"], v["compareAtPrice"]) for v in vs).most_common():
        print("  %-22s x%-3d %s" % (str(k), n, "" if k == (PRICE, COMPARE) else "<-- not the brief's price"))

    off = [v for v in vs if (v["price"], v["compareAtPrice"]) != (PRICE, COMPARE)]
    if not off:
        print("\n  every variant is already %s / %s - nothing to do" % (PRICE, COMPARE))
        return
    print("\n  %d variant(s) to correct:" % len(off))
    for v in off:
        print("    %-30s %s / %s  ->  %s / %s"
              % (v["title"], v["price"], v["compareAtPrice"], PRICE, COMPARE))
    if not apply:
        print("\n  DRY RUN - nothing written. Re-run with --apply.")
        return
    d = gql("""mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){
      productVariantsBulkUpdate(productId:$p, variants:$v){
        productVariants{id title price compareAtPrice}
        userErrors{field message}}}""",
            {"p": prod["id"],
             "v": [{"id": v["id"], "price": PRICE, "compareAtPrice": COMPARE} for v in off]})
    errs = d["productVariantsBulkUpdate"]["userErrors"]
    if errs:
        raise SystemExit("  REFUSED: %s" % json.dumps(errs))
    for v in d["productVariantsBulkUpdate"]["productVariants"]:
        print("    set %-30s %s / %s" % (v["title"], v["price"], v["compareAtPrice"]))


if __name__ == "__main__":
    main()
