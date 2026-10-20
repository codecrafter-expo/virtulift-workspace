# -*- coding: utf-8 -*-
"""Print a product's media in gallery order, grouped by the colour in its alt text."""
import re, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

COLOURS = ["Black", "Carbon", "Hot Fudge", "Grass Grey Green", "Volcanic Ash", "Evening Red"]
Q = """query($id:ID!,$c:String){ product(id:$id){ title
  media(first:250, after:$c){ pageInfo{ hasNextPage endCursor }
    nodes{ ... on MediaImage { id alt image{ url } } } } } }"""


def media(pid):
    rows, cur = [], None
    while True:
        p = gql(Q, {"id": "gid://shopify/Product/%s" % pid, "c": cur})["product"]
        d = p["media"]
        rows += [n for n in d["nodes"] if n and n.get("image")]
        if not d["pageInfo"]["hasNextPage"]:
            return p["title"], rows
        cur = d["pageInfo"]["endCursor"]


for pid in sys.argv[1:]:
    title, rows = media(pid)
    print("\n=== %s  %s  (%d media)" % (pid, title, len(rows)))
    for col in COLOURS:
        mine = [(i, r) for i, r in enumerate(rows) if (r["alt"] or "").startswith(col)]
        names = []
        for i, r in mine:
            f = r["image"]["url"].split("/")[-1].split("?")[0]
            f = re.sub(r"^celeste-(gallery|uniform-shadow)-mobile-", "", f)
            f = re.sub(r"-2026\d+(_\w+)?\.png$", "", f)
            names.append("%d:%s" % (i, f.replace(col.lower().replace(" ", "-") + "-", "")))
        print("  %-17s %2d  %s" % (col, len(mine), " ".join(names)))
