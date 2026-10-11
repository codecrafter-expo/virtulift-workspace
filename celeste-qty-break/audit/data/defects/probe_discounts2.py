"""Which ACTIVE discount reaches which of our 5 products? Plus any App (Function) discounts."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
dd = json.load(open(os.path.join(OUT, "probe_discounts.json"), encoding="utf-8"))
po = json.load(open(os.path.join(OUT, "probe_offers.json"), encoding="utf-8"))

# ---- all discountNodes (automatic + code + app) so Functions show up ----
Q = """
query($cursor:String){
  discountNodes(first:50, after:$cursor){
    pageInfo{ hasNextPage endCursor }
    nodes{ id discount{ __typename
      ... on DiscountAutomaticApp{ title status startsAt endsAt discountClass appDiscountType{ functionId title targetType } }
      ... on DiscountCodeApp{ title status discountClass appDiscountType{ functionId title } }
      ... on DiscountAutomaticBasic{ title status }
      ... on DiscountAutomaticBxgy{ title status }
      ... on DiscountCodeBasic{ title status }
      ... on DiscountCodeBxgy{ title status }
      ... on DiscountCodeFreeShipping{ title status }
      ... on DiscountAutomaticFreeShipping{ title status }
    } }
  }
}
"""
allnodes, cur = [], None
while True:
    d = gql(Q, {"cursor": cur})["discountNodes"]
    allnodes.extend(d["nodes"])
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
apps = [n for n in allnodes if "App" in n["discount"]["__typename"]]
print("discountNodes total:", len(allnodes), "| App/Function discounts:", len(apps))
for n in apps:
    x = n["discount"]
    print("  %-22s %-9s %s | fn=%s" % (x["__typename"], x.get("status"), x.get("title"),
          (x.get("appDiscountType") or {}).get("functionId")))

# ---- map ACTIVE automatic discounts onto our products ----
prod_cols = {k: set(c["handle"] for c in v["collections"]) for k, v in po.items() if k != "_collections_resolved"}
prod_handle = {k: v["handle"] for k, v in po.items() if k != "_collections_resolved"}

reach = {k: [] for k in prod_cols}
for n in dd["nodes"]:
    x = n["automaticDiscount"]
    if x.get("status") != "ACTIVE":
        continue
    tname = x["__typename"]
    targets = []
    if tname == "DiscountAutomaticBasic":
        it = x["customerGets"]["items"]
        if it.get("allItems"):
            targets = ["__ALL__"]
        elif "collections" in it and it["collections"]:
            targets = [c["handle"] for c in it["collections"]["nodes"]]
        elif "products" in it and it["products"]:
            targets = ["product:" + p["handle"] for p in it["products"]["nodes"]]
        val = x["customerGets"]["value"]
        mr = x.get("minimumRequirement") or {}
        rule = {"percentage": val.get("percentage"),
                "amount": (val.get("amount") or {}).get("amount"),
                "eachItem": val.get("appliesOnEachItem"),
                "minQty": mr.get("greaterThanOrEqualToQuantity"),
                "minSubtotal": (mr.get("greaterThanOrEqualToSubtotal") or {}).get("amount")}
    else:
        cb = x["customerBuys"]["items"]
        if cb.get("allItems"):
            targets = ["__ALL__"]
        elif "collections" in cb and cb["collections"]:
            targets = [c["handle"] for c in cb["collections"]["nodes"]]
        elif "products" in cb and cb["products"]:
            targets = ["product:" + p["handle"] for p in cb["products"]["nodes"]]
        rule = {"bxgy": True}
    for k in prod_cols:
        hit = ("__ALL__" in targets or ("product:" + prod_handle[k]) in targets
               or bool(prod_cols[k] & set(targets)))
        if hit:
            reach[k].append({"title": x.get("title"), "type": tname, "targets": targets, "rule": rule})

res = {"app_function_discounts": apps, "active_reach": reach,
       "product_collections": {k: sorted(v) for k, v in prod_cols.items()}}
for k, v in reach.items():
    print("\n==", k, prod_handle[k])
    print("   collections:", ", ".join(sorted(prod_cols[k])))
    for r in v:
        print("   ACTIVE ->", r["title"], "|", r["rule"], "| via", r["targets"][:4])

with open(os.path.join(OUT, "probe_discount_reach.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("\nWROTE probe_discount_reach.json")
