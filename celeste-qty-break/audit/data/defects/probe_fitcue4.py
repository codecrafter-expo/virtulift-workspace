"""Accurate census: every product's templateSuffix, so we know exactly who is served the bad cue."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
PQ = """query($cursor:String){ products(first:150, after:$cursor){
  pageInfo{hasNextPage endCursor}
  nodes{ legacyResourceId handle title status templateSuffix } } }"""
prods, cur = [], None
while True:
    r = gql(PQ, {"cursor": cur})["products"]
    prods.extend(r["nodes"])
    if not r["pageInfo"]["hasNextPage"]:
        break
    cur = r["pageInfo"]["endCursor"]

tally = {}
for p in prods:
    key = p["templateSuffix"] or "(default product.json)"
    t = tally.setdefault(key, {"ACTIVE": 0, "DRAFT": 0, "UNLISTED": 0, "ARCHIVED": 0})
    t[p["status"]] = t.get(p["status"], 0) + 1
print("total products:", len(prods))
for k in sorted(tally, key=lambda x: -sum(tally[x].values())):
    print("  %-28s %s" % (k, tally[k]))

affected = [p for p in prods if p["templateSuffix"] == "buy-2-get-1-free"]
print("\nON buy-2-get-1-free template:", len(affected),
      "| ACTIVE:", sum(1 for p in affected if p["status"] == "ACTIVE"))

res = {"total_products": len(prods), "tally_by_template_suffix": tally,
       "affected_count": len(affected),
       "affected_active_count": sum(1 for p in affected if p["status"] == "ACTIVE"),
       "affected": [{"id": p["legacyResourceId"], "handle": p["handle"], "title": p["title"],
                     "status": p["status"]} for p in affected]}
with open(os.path.join(OUT, "probe_template_census.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_template_census.json")
