# -*- coding: utf-8 -*-
"""Read-only: pull theme files into celeste-pdp-square-gallery/pull/<theme>/<path>."""
import sys, os, hashlib
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:50){ nodes{
  filename size body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""

def main():
    theme, names = sys.argv[1], sys.argv[2:]
    t = gql(Q, {"id": "gid://shopify/OnlineStoreTheme/%s" % theme, "n": names})["theme"]
    print("theme %s role=%s name=%r" % (theme, t["role"], t["name"]))
    got = {n["filename"]: n for n in t["files"]["nodes"]}
    for fn in names:
        n = got.get(fn)
        if not n or not n.get("body"):
            print("  MISSING  %s" % fn); continue
        b = n["body"]["content"]
        out = os.path.join(ROOT, "pull", theme, fn)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8", newline="").write(b)
        print("  %8d  %s" % (len(b.encode("utf-8")), fn))

main()
