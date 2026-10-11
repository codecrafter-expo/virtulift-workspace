"""Exact renderer lines for the rating/review count on the pack pages (MAIN theme, read-only)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
WANT = {
    "sections/shopdev-halara-legging-product-page-new.liquid": [(1, 16), (250, 275), (425, 440), (975, 995)],
    "snippets/pdp-title-block.liquid": [(10, 75)],
    "sections/celeste-product-reviews.liquid": [(25, 80)],
    "templates/product.tc-pack.json": [(35, 42), (545, 575), (1210, 1225)],
    "snippets/gs-json-ld.liquid": [(20, 40)],
    "snippets/tc-rating-data.liquid": [(1, 12)],
}
TQ = """query($id:ID!,$names:[String!]){ theme(id:$id){ name role files(filenames:$names, first:20){
  nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
d = gql(TQ, {"id": "gid://shopify/OnlineStoreTheme/146022301747", "names": list(WANT)})["theme"]
res = {}
for n in d["files"]["nodes"]:
    body = ((n["body"] or {}).get("content") or "").split("\n")
    chunks = []
    for a, b in WANT[n["filename"]]:
        seg = [{"line": i + 1, "text": body[i]} for i in range(a - 1, min(b, len(body)))]
        chunks.append(seg)
    res[n["filename"]] = chunks
    print("\n########", n["filename"], "(%d lines)" % len(body))
    for seg in chunks:
        for row in seg:
            t = row["text"].rstrip()
            if t.strip():
                print("  %5d | %s" % (row["line"], t[:200]))
        print("  ---")

with open(os.path.join(OUT, "probe_reviews_lines.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
