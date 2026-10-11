"""Exhaustive hunt for the backwards fit cue across products, metaobjects, shop MFs and both themes."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
# the defect: "size up" paired with "compression" (any punctuation / casing)
PAT = re.compile(r"size[\s\-]*up[^.;\n]{0,60}compress", re.I)
LOOSE = re.compile(r"size[\s\-]*up", re.I)

hits = {"products": [], "shop": [], "metaobjects": [], "themes": {}, "pages": [], "articles": []}

# ---------- products ----------
PQ = """
query($cursor:String){
  products(first:30, after:$cursor){
    pageInfo{ hasNextPage endCursor }
    nodes{ id legacyResourceId handle title status descriptionHtml
      metafields(first:150){ nodes{ namespace key type value } } }
  }
}
"""
cur, nprod = None, 0
while True:
    d = gql(PQ, {"cursor": cur})["products"]
    for p in d["nodes"]:
        nprod += 1
        found = []
        if p.get("descriptionHtml") and PAT.search(p["descriptionHtml"]):
            found.append({"field": "descriptionHtml", "excerpt": PAT.search(p["descriptionHtml"]).group(0)})
        for m in p["metafields"]["nodes"]:
            v = m["value"] or ""
            if PAT.search(v):
                for mm in PAT.finditer(v):
                    found.append({"field": "%s.%s" % (m["namespace"], m["key"]), "type": m["type"],
                                  "excerpt": mm.group(0)})
        if found:
            hits["products"].append({"id": p["legacyResourceId"], "handle": p["handle"],
                                     "title": p["title"], "status": p["status"], "hits": found})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("products scanned:", nprod, "| with the backwards cue:", len(hits["products"]))

# ---------- shop metafields ----------
try:
    SQ = """query{ shop{ metafields(first:200){ nodes{ namespace key type value } } } }"""
    for m in gql(SQ)["shop"]["metafields"]["nodes"]:
        if PAT.search(m["value"] or ""):
            hits["shop"].append({"field": "%s.%s" % (m["namespace"], m["key"]),
                                 "excerpt": PAT.search(m["value"]).group(0)})
except Exception as e:
    hits["shop"] = [{"error": str(e)[:200]}]
print("shop metafield hits:", len(hits["shop"]))

# ---------- metaobjects ----------
try:
    DQ = """query{ metaobjectDefinitions(first:50){ nodes{ type name } } }"""
    types = [n["type"] for n in gql(DQ)["metaobjectDefinitions"]["nodes"]]
    MQ = """query($t:String!,$cursor:String){ metaobjects(type:$t, first:50, after:$cursor){
      pageInfo{hasNextPage endCursor} nodes{ id handle type fields{ key value } } } }"""
    for t in types:
        c = None
        while True:
            d = gql(MQ, {"t": t, "cursor": c})["metaobjects"]
            for mo in d["nodes"]:
                for f in mo["fields"]:
                    if PAT.search(f["value"] or ""):
                        hits["metaobjects"].append({"type": t, "handle": mo["handle"], "id": mo["id"],
                                                    "field": f["key"], "excerpt": PAT.search(f["value"]).group(0)})
            if not d["pageInfo"]["hasNextPage"]:
                break
            c = d["pageInfo"]["endCursor"]
except Exception as e:
    hits["metaobjects"].append({"error": str(e)[:200]})
print("metaobject hits:", len([h for h in hits['metaobjects'] if 'error' not in h]))

# ---------- pages & articles ----------
try:
    GQ = """query($cursor:String){ pages(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
      nodes{ id handle title body } } }"""
    c = None
    while True:
        d = gql(GQ, {"cursor": c})["pages"]
        for p in d["nodes"]:
            if PAT.search(p.get("body") or ""):
                hits["pages"].append({"handle": p["handle"], "title": p["title"],
                                      "excerpt": PAT.search(p["body"]).group(0)})
        if not d["pageInfo"]["hasNextPage"]:
            break
        c = d["pageInfo"]["endCursor"]
except Exception as e:
    hits["pages"].append({"error": str(e)[:200]})

# ---------- themes (read-only) ----------
THEMES = {"146164154419": "DEV (sandbox)", "146022301747": "LIVE/MAIN (read-only)"}
TQ = """query($id:ID!,$cursor:String){ theme(id:$id){ id name role
  files(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
    nodes{ filename body{ __typename ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
for tid, label in THEMES.items():
    c, found, nfiles = None, [], 0
    while True:
        d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/%s" % tid, "cursor": c})["theme"]
        f = d["files"]
        for n in f["nodes"]:
            nfiles += 1
            body = (n["body"] or {}).get("content") or ""
            for mm in PAT.finditer(body):
                line = body[:mm.start()].count("\n") + 1
                found.append({"filename": n["filename"], "line": line, "excerpt": mm.group(0)})
        if not f["pageInfo"]["hasNextPage"]:
            break
        c = f["pageInfo"]["endCursor"]
    hits["themes"][tid] = {"label": label, "name": d["name"], "role": d["role"],
                           "files_scanned": nfiles, "hits": found}
    print("theme %s (%s role=%s): %d files, %d hits" % (tid, d["name"], d["role"], nfiles, len(found)))
    for h in found:
        print("   ", h["filename"], "L%d" % h["line"], "|", h["excerpt"])

with open(os.path.join(OUT, "probe_fitcue.json"), "w", encoding="utf-8") as f:
    json.dump({"pattern": PAT.pattern, "products_scanned": nprod, "hits": hits}, f, indent=1, ensure_ascii=False)
print("WROTE probe_fitcue.json")
for p in hits["products"]:
    print("  PRODUCT", p["id"], p["status"], p["handle"][:60], [h["field"] for h in p["hits"]])
