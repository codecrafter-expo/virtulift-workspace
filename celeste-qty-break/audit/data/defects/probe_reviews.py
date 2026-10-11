"""Where does the rendered rating/review count come from? Scan both themes for the keys."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
KEYS = ["pdp_review_count", "pdp_rating", "celeste_reviews", "gymshark_review",
        "review_count", "reviews_count"]
PATS = {k: re.compile(re.escape(k)) for k in KEYS}
THEMES = {"146164154419": "DEV", "146022301747": "MAIN"}
TQ = """query($id:ID!,$cursor:String){ theme(id:$id){ name role
  files(first:50, after:$cursor){ pageInfo{hasNextPage endCursor}
    nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""

res = {}
for tid, label in THEMES.items():
    cur, hits, n = None, {}, 0
    while True:
        d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/%s" % tid, "cursor": cur})["theme"]
        f = d["files"]
        for node in f["nodes"]:
            n += 1
            body = (node["body"] or {}).get("content") or ""
            if not body:
                continue
            for k, p in PATS.items():
                for m in p.finditer(body):
                    line = body[:m.start()].count("\n") + 1
                    ctx = body[max(0, m.start() - 160):m.start() + 200].replace("\n", " ")
                    hits.setdefault(k, []).append({"filename": node["filename"], "line": line,
                                                   "context": re.sub(r"\s+", " ", ctx)})
        if not f["pageInfo"]["hasNextPage"]:
            break
        cur = f["pageInfo"]["endCursor"]
    res[tid] = {"label": label, "name": d["name"], "role": d["role"], "files": n,
                "hits": {k: v for k, v in hits.items()}}
    print("=== theme", tid, label, d["role"], "files", n)
    for k, v in hits.items():
        files = {}
        for h in v:
            files.setdefault(h["filename"], []).append(h["line"])
        print("  ", k, "->", len(v), "occurrences in", len(files), "files")
        for fn, lines in sorted(files.items()):
            print("      %-52s L%s" % (fn, ",".join(str(x) for x in lines[:12])))

with open(os.path.join(OUT, "probe_reviews_theme.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_reviews_theme.json")
