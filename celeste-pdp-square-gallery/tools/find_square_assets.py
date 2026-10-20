# -*- coding: utf-8 -*-
"""Find the square gallery images on the Files CDN (celeste-gallery-* and friends)."""
import sys, re, collections
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

Q = """query($q:String!,$c:String){ files(first:250, query:$q, after:$c){
  pageInfo{ hasNextPage endCursor }
  nodes{ ... on MediaImage { id alt image{ url width height } createdAt } } } }"""

rows, cur = [], None
while True:
    d = gql(Q, {"q": "filename:celeste-gallery*", "c": cur})["files"]
    rows += [n for n in d["nodes"] if n and n.get("image")]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("celeste-gallery* files: %d" % len(rows))
shapes = collections.Counter()
by_colour = collections.defaultdict(list)
for n in rows:
    im = n["image"]
    name = im["url"].split("/")[-1].split("?")[0]
    shapes["%sx%s" % (im["width"], im["height"])] += 1
    m = re.match(r"celeste-gallery-(mobile|desktop)-(.+?)-(hero|\d+|[a-z]+)[-_]", name)
    key = m.group(2) if m else "?"
    by_colour[key].append((name, im["width"], im["height"]))

print("\nshapes:")
for k, v in shapes.most_common():
    sq = "  <== SQUARE" if k.split("x")[0] == k.split("x")[1] else ""
    print("  %4d  %s%s" % (v, k, sq))

print("\nby colour token:")
for k in sorted(by_colour):
    sq = sum(1 for _, w, h in by_colour[k] if w == h)
    print("  %-26s %2d files, %d square" % (k, len(by_colour[k]), sq))
    for name, w, h in sorted(by_colour[k])[:10]:
        print("       %5dx%-5d %s" % (w, h, name))
