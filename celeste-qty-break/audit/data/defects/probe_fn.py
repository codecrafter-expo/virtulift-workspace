"""Does the per-product B2G1F Function cover bootcut? And does anything target buy-3-for-99?"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
FN_NODE = None

# find the B2G1F function node id
Q = """query($cursor:String){ discountNodes(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
  nodes{ id discount{ __typename ... on DiscountAutomaticApp{ title status appDiscountType{ functionId } } } } } }"""
cur = None
while True:
    d = gql(Q, {"cursor": cur})["discountNodes"]
    for n in d["nodes"]:
        x = n["discount"]
        if x.get("title") == "Buy 2, Get 1 Free (per product)":
            FN_NODE = n["id"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("B2G1F function node:", FN_NODE)

res = {"fn_node": FN_NODE}
if FN_NODE:
    MQ = """query($id: ID!){ discountNode(id:$id){ id
      metafields(first:50){ nodes{ namespace key type value } }
      discount{ __typename ... on DiscountAutomaticApp{ title status discountClass combinesWith{ orderDiscounts productDiscounts shippingDiscounts } } } } }"""
    d = gql(MQ, {"id": FN_NODE})["discountNode"]
    mfs = {"%s.%s" % (n["namespace"], n["key"]): n["value"] for n in d["metafields"]["nodes"]}
    res["fn_metafields"] = mfs
    res["fn_discount"] = d["discount"]
    print("fn combinesWith:", d["discount"].get("combinesWith"))
    for k, v in mfs.items():
        print("  mf", k, "=", v[:600])

# does ANY discount (any status) target the buy-3-for-99 collection?
AQ = """query($cursor:String){ automaticDiscountNodes(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
 nodes{ id automaticDiscount{ __typename
  ... on DiscountAutomaticBasic{ title status customerGets{ items{ __typename
      ... on DiscountCollections{ collections(first:25){ nodes{ handle } } } } } }
  ... on DiscountAutomaticBxgy{ title status customerBuys{ items{ __typename
      ... on DiscountCollections{ collections(first:25){ nodes{ handle } } } } } } } } } }"""
hits, cur = [], None
while True:
    d = gql(AQ, {"cursor": cur})["automaticDiscountNodes"]
    for n in d["nodes"]:
        x = n["automaticDiscount"]
        node = x.get("customerGets") or x.get("customerBuys") or {}
        it = node.get("items") or {}
        cols = [c["handle"] for c in ((it.get("collections") or {}).get("nodes") or [])]
        if "buy-3-for-99" in cols:
            hits.append({"title": x.get("title"), "status": x.get("status"), "type": x["__typename"]})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
res["discounts_targeting_buy_3_for_99"] = hits
print("\ndiscounts targeting buy-3-for-99:", hits or "NONE  <-- dead collection")

with open(os.path.join(OUT, "probe_function.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_function.json")
