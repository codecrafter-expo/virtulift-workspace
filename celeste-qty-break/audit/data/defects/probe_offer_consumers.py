"""Which theme files consume each offer_* metafield? (MAIN, read-only) + cl-offer.liquid body."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
KEYS = ["offer_family", "offer_type", "offer_collection", "offer_primary_label",
        "offer_secondary_label", "offer_quantity_primary", "offer_quantity_secondary",
        "promo_text_short", "pdp_promo_text", "pdp_promo_collection", "promo_text"]
TQ = """query($id:ID!,$cursor:String){ theme(id:$id){ name role
  files(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
    nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
cur, use = None, {k: {} for k in KEYS}
while True:
    d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/146022301747", "cursor": cur})["theme"]
    f = d["files"]
    for n in f["nodes"]:
        body = (n["body"] or {}).get("content") or ""
        if not body:
            continue
        for k in KEYS:
            c = len(re.findall(r"\b%s\b" % re.escape(k), body))
            if c:
                use[k][n["filename"]] = c
    if not f["pageInfo"]["hasNextPage"]:
        break
    cur = f["pageInfo"]["endCursor"]
for k in KEYS:
    print("%-28s %s" % (k, json.dumps(use[k])))

# cl-offer.liquid in full
d = gql("""query($id:ID!,$names:[String!]){ theme(id:$id){ files(filenames:$names,first:5){
  nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }""",
        {"id": "gid://shopify/OnlineStoreTheme/146022301747",
         "names": ["snippets/cl-offer.liquid"]})["theme"]
body = (d["files"]["nodes"][0]["body"] or {}).get("content") or "" if d["files"]["nodes"] else ""
print("\n######## snippets/cl-offer.liquid (%d lines)" % body.count("\n"))
print(body[:9000])
with open(os.path.join(OUT, "probe_offer_consumers.json"), "w", encoding="utf-8") as fh:
    json.dump({"consumers": use, "cl_offer_liquid": body}, fh, indent=1, ensure_ascii=False)
