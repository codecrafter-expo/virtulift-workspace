"""Hardcoded rating/review_count settings inside the pack templates (DEV + MAIN, read-only)."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
FILES = ["templates/product.tc-pack.json", "templates/product.tc-pack-plus.json",
         "templates/product.buy-2-get-1-free.json"]
TQ = """query($id:ID!,$names:[String!]){ theme(id:$id){ name role files(filenames:$names, first:10){
  nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
KEYS = ("rating", "review_count", "reviews_count", "rating_suffix")
res = {}
for tid in ("146164154419", "146022301747"):
    d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/%s" % tid, "names": FILES})["theme"]
    res[tid] = {"role": d["role"], "files": {}}
    print("=== theme", tid, d["role"])
    for n in d["files"]["nodes"]:
        raw = (n["body"] or {}).get("content") or ""
        tpl = json.loads(re.sub(r"/\*.*?\*/", "", raw, flags=re.S))
        found = []
        def walk(node, path):
            if isinstance(node, dict):
                for k, v in node.items():
                    if k in KEYS and not isinstance(v, (dict, list)):
                        found.append({"json_path": " > ".join(path + [k]), "value": v})
                    walk(v, path + [k])
            elif isinstance(node, list):
                for i, v in enumerate(node):
                    walk(v, path + [str(i)])
        walk(tpl, [])
        res[tid]["files"][n["filename"]] = found
        print("  --", n["filename"], len(found), "hits")
        for f in found:
            print("     %s = %r" % (f["json_path"], f["value"]))
with open(os.path.join(OUT, "probe_tpl_rating_settings.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_tpl_rating_settings.json")
