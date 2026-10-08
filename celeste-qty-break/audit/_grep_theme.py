import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql
theme = sys.argv[1]; needle = sys.argv[2]
gid = "gid://shopify/OnlineStoreTheme/%s" % theme
hits = []
for pat in ["snippets/*", "sections/*", "templates/*", "assets/*.js", "layout/*", "blocks/*", "config/*", "locales/en.default.json"]:
    after = None
    while True:
        q = """query($id:ID!,$n:[String!],$a:String){ theme(id:$id){ name role files(filenames:$n, first:50, after:$a){
              nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } pageInfo { hasNextPage endCursor } } } }"""
        d = gql(q, {"id": gid, "n": [pat], "a": after})["theme"]
        for n in d["files"]["nodes"]:
            c = (n.get("body") or {}).get("content") or ""
            if needle in c:
                idx = [m.start() for m in re.finditer(re.escape(needle), c)]
                hits.append((n["filename"], len(idx), c[max(0, idx[0]-120): idx[0]+160].replace("\n", " ")))
        if not d["files"]["pageInfo"]["hasNextPage"]: break
        after = d["files"]["pageInfo"]["endCursor"]
print(d["name"], d["role"])
for h in hits: print("HIT", h[0], h[1], "|", h[2][:280])
print("total files hit:", len(hits))
