"""Who is served the backwards cue? Products on templateSuffix buy-2-get-1-free, and the exact JSON path."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
BAD = "size up for more compression"

# --- locate the string inside the template JSON (section id / block id / setting key) ---
TQ = """query($id:ID!,$names:[String!]){ theme(id:$id){ name role files(filenames:$names, first:5){
  nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/146022301747",
             "names": ["templates/product.buy-2-get-1-free.json"]})["theme"]
raw = (d["files"]["nodes"][0]["body"] or {}).get("content") or ""
tpl = json.loads(re.sub(r"/\*.*?\*/", "", raw, flags=re.S))

paths = []
def walk(node, path):
    if isinstance(node, dict):
        for k, v in node.items():
            walk(v, path + [k])
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, path + [str(i)])
    elif isinstance(node, str) and BAD.lower() in node.lower():
        paths.append({"json_path": " > ".join(path), "value": node})
walk(tpl, [])
print("occurrences inside templates/product.buy-2-get-1-free.json:", len(paths))
for p in paths:
    print("  path:", p["json_path"])
    print("  value:", p["value"][:400])

# --- which products render that template? ---
PQ = """query($cursor:String){ products(first:100, after:$cursor, query:"template_suffix:buy-2-get-1-free"){
  pageInfo{hasNextPage endCursor}
  nodes{ id legacyResourceId handle title status templateSuffix onlineStoreUrl } } }"""
prods, cur = [], None
while True:
    r = gql(PQ, {"cursor": cur})["products"]
    prods.extend(r["nodes"])
    if not r["pageInfo"]["hasNextPage"]:
        break
    cur = r["pageInfo"]["endCursor"]
print("\nproducts on templateSuffix=buy-2-get-1-free:", len(prods))
by_status = {}
for p in prods:
    by_status[p["status"]] = by_status.get(p["status"], 0) + 1
print("   by status:", by_status)

# the five products we care about
WATCH = {"7999863226419": "straight pack copy", "8003770712115": "plus pack copy",
         "7988999553075": "plus donor", "7847409844275": "flare", "7844806590515": "bootcut"}
for p in prods:
    if str(p["legacyResourceId"]) in WATCH:
        print("   WATCHED:", p["legacyResourceId"], WATCH[str(p["legacyResourceId"])], p["status"])

res = {"template": "templates/product.buy-2-get-1-free.json", "theme_main": "146022301747",
       "occurrences": paths,
       "products_on_template": [{"id": p["legacyResourceId"], "handle": p["handle"], "title": p["title"],
                                 "status": p["status"], "url": p.get("onlineStoreUrl")} for p in prods],
       "counts_by_status": by_status}
with open(os.path.join(OUT, "probe_fitcue_owners.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_fitcue_owners.json")
