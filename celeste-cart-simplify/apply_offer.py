"""Move the four Complete Your Fit tops onto Buy 2, Get 1 Free - and ONLY that offer.

Owner's call 2026-10-06: "keep all the offers the same as buy 2 get 1 free because it is an
offer that the customer obviously likes and is familiar with since they added product to cart
already based on that offer."  Verified: every legging IS in buy-2-get-1-free and NOT in
offer-volume-break, so that reasoning holds - the shopper really did add on this offer.

Why it also REMOVES offer-volume-break: "Buy 2, Save 10%" / "Buy 3, Save 20%" are both
productDiscounts:true, as is the B2G1F function, so leaving a top in both makes them STACK
(3 x $19.95 would settle at $31.92, not $39.90). One offer per product is the whole point.

DRY RUN by default. Pass --apply to write. This changes LIVE pricing store-wide, not just
the cart rail.
"""
import io, json, sys, urllib.request
APPLY = "--apply" in sys.argv
env = {}
for line in io.open("C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env", encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1); env[k.strip()] = v.strip()
def gql(q, v=None):
    r = urllib.request.Request("https://%s/admin/api/2024-10/graphql.json" % env["SHOPIFY_SHOP"],
        data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": env["SHOPIFY_ADMIN_TOKEN"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r))
    if "errors" in d: sys.exit("GraphQL: %s" % d["errors"])
    return d["data"]
TOPS = ["ultrasculpt-twist-tank",
        "celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743",
        "celeste-in-my-feels-tank-tops",
        "celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134"]
CQ = '''query($h:String!){collectionByHandle(handle:$h){id title ruleSet{appliedDisjunctively rules{column relation condition}} productsCount{count}}}'''
colls = {}
for h in ("buy-2-get-1-free", "offer-volume-break"):
    c = gql(CQ, {"h": h})["collectionByHandle"]
    colls[h] = c
    print("%-20s %s  products=%d  type=%s" % (h, c["id"].split("/")[-1], c["productsCount"]["count"],
          "SMART (rule-based - cannot edit membership)" if c["ruleSet"] else "MANUAL"))
if colls["buy-2-get-1-free"]["ruleSet"] or colls["offer-volume-break"]["ruleSet"]:
    sys.exit("REFUSED: a smart collection's membership is set by its rules, not by this script.")
PQ = '''query($h:String!){productByHandle(handle:$h){id title variants(first:1){nodes{price}}}}'''
ids = []
for h in TOPS:
    p = gql(PQ, {"h": h})["productByHandle"]
    pr = float(p["variants"]["nodes"][0]["price"])
    ids.append(p["id"])
    print("  %-30s $%-6.2f  qty2 %6.2f -> %6.2f   qty3 %6.2f -> %6.2f"
          % (p["title"][:30], pr, pr*2*0.9, pr*2, pr*3*0.8, pr*2))
if not APPLY:
    print("\nDRY RUN - nothing written. Re-run with --apply to move all four.")
    sys.exit(0)
M_ADD = '''mutation($id:ID!,$ids:[ID!]!){collectionAddProducts(id:$id,productIds:$ids){userErrors{message}}}'''
M_DEL = '''mutation($id:ID!,$ids:[ID!]!){collectionRemoveProducts(id:$id,productIds:$ids){userErrors{message}}}'''
for mut, h, what in ((M_ADD, "buy-2-get-1-free", "added to"), (M_DEL, "offer-volume-break", "removed from")):
    r = gql(mut, {"id": colls[h]["id"], "ids": ids})
    errs = list(r.values())[0]["userErrors"]
    print("%s %s: %s" % (what, h, errs or "OK"))
print("\nDone. Re-run: python Desktop/celeste-qty-break/tools/price_guard.py")
