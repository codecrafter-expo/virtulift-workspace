"""Ground truth: offer metafields + collections + live discount objects for the 5 products."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
PRODUCTS = {
    "pack_straight_copy": 7999863226419,
    "pack_plus_copy": 8003770712115,
    "plus_donor_live": 7988999553075,
    "flare_live": 7847409844275,
    "bootcut_live": 7844806590515,
}

Q = """
query($id: ID!){
  product(id:$id){
    id legacyResourceId title handle status templateSuffix totalInventory
    priceRangeV2{ minVariantPrice{ amount } maxVariantPrice{ amount } }
    collections(first:50){ nodes{ id handle title } }
    metafields(first:120){ nodes{ namespace key type value } }
  }
}
"""

out = {}
for name, pid in PRODUCTS.items():
    d = gql(Q, {"id": "gid://shopify/Product/%d" % pid})["product"]
    mfs = {}
    for n in d["metafields"]["nodes"]:
        mfs["%s.%s" % (n["namespace"], n["key"])] = {"type": n["type"], "value": n["value"]}
    out[name] = {
        "id": pid,
        "gid": d["id"],
        "title": d["title"],
        "handle": d["handle"],
        "status": d["status"],
        "templateSuffix": d["templateSuffix"],
        "totalInventory": d["totalInventory"],
        "price_min": d["priceRangeV2"]["minVariantPrice"]["amount"],
        "price_max": d["priceRangeV2"]["maxVariantPrice"]["amount"],
        "collections": [{"id": c["id"], "handle": c["handle"], "title": c["title"]}
                        for c in d["collections"]["nodes"]],
        "metafields": mfs,
    }
    print(name, d["handle"], d["status"], "collections:", len(out[name]["collections"]))

# resolve every collection gid referenced by an offer_collection / pdp_promo_collection metafield
gids = set()
for v in out.values():
    for k, mf in v["metafields"].items():
        if k.endswith("offer_collection") or k.endswith("promo_collection"):
            val = mf["value"]
            if val.startswith("gid://shopify/Collection/"):
                gids.add(val)
            elif val.startswith("["):
                try:
                    for g in json.loads(val):
                        if isinstance(g, str) and g.startswith("gid://"):
                            gids.add(g)
                except Exception:
                    pass

CQ = """query($id: ID!){ collection(id:$id){ id handle title productsCount{count} } }"""
cols = {}
for g in sorted(gids):
    try:
        c = gql(CQ, {"id": g})["collection"]
        cols[g] = None if c is None else {"handle": c["handle"], "title": c["title"],
                                          "products": c["productsCount"]["count"]}
    except Exception as e:
        cols[g] = {"error": str(e)[:200]}
    print("COLLECTION", g, cols[g])
out["_collections_resolved"] = cols

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "probe_offers.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("WROTE", os.path.join(OUT, "probe_offers.json"))
