# -*- coding: utf-8 -*-
"""Search every file of a theme for a literal string; print filename + 1-line context."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

theme, needle = sys.argv[1], sys.argv[2]
LIST = """query($id:ID!,$c:String){ theme(id:$id){ files(first:250, after:$c){
  pageInfo{ hasNextPage endCursor } nodes{ filename size } } } }"""
GET = """query($id:ID!,$n:[String!]){ theme(id:$id){ files(filenames:$n, first:20){ nodes{
  filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
gid = "gid://shopify/OnlineStoreTheme/%s" % theme
names, cur = [], None
while True:
    d = gql(LIST, {"id": gid, "c": cur})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("files: %d" % len(names))
hits = 0
for i in range(0, len(names), 20):
    batch = names[i:i + 20]
    for n in gql(GET, {"id": gid, "n": batch})["theme"]["files"]["nodes"]:
        b = n.get("body") or {}
        c = b.get("content")
        if not c or needle not in c:
            continue
        hits += 1
        count = c.count(needle)
        print("\n%s  (%d hits)" % (n["filename"], count))
        idx = 0
        for _ in range(min(count, 3)):
            idx = c.find(needle, idx)
            print("    ...%s..." % c[max(0, idx - 90):idx + 110].replace("\n", " "))
            idx += 1
print("\nfiles containing %r: %d" % (needle, hits))
