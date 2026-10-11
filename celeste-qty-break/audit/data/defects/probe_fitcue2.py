"""Exact strings + owners for each fit-cue occurrence; also check the two pack templates."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
FILES = ["templates/product.buy-2-get-1-free.json", "templates/product.tc-pack.json",
         "templates/product.tc-pack-plus.json", "templates/collection.offer.json",
         "templates/collection.canvas-sidebar.json", "templates/collection.best-seller-clone.json",
         "templates/collection.hl-bestsellers.json", "snippets/clx-pack-guide.liquid",
         "snippets/clx-pack.liquid"]
PAT = re.compile(r"[^\"\\]{0,120}size[\s\-]*(?:up|down)[^\"\\]{0,120}compress[^\"\\]{0,120}", re.I)

TQ = """query($id:ID!,$names:[String!]){ theme(id:$id){ id name role
  files(filenames:$names, first:30){ nodes{ filename size
    body{ __typename ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""

res = {}
for tid in ("146164154419", "146022301747"):
    d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/%s" % tid, "names": FILES})["theme"]
    res[tid] = {"name": d["name"], "role": d["role"], "files": {}}
    for n in d["files"]["nodes"]:
        body = (n["body"] or {}).get("content") or ""
        ms = [m.group(0).strip() for m in PAT.finditer(body)]
        res[tid]["files"][n["filename"]] = {"size": n["size"], "matches": ms,
                                            "present": True}
    for f in FILES:
        res[tid]["files"].setdefault(f, {"present": False})

for tid, v in res.items():
    print("=== theme", tid, v["role"], v["name"][:50])
    for f, info in v["files"].items():
        if not info.get("present"):
            print("   [absent]", f)
            continue
        if info["matches"]:
            for m in info["matches"]:
                print("   HIT %s :: %s" % (f, m))
        else:
            print("   clean  ", f)

with open(os.path.join(OUT, "probe_fitcue_exact.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)
print("WROTE probe_fitcue_exact.json")
