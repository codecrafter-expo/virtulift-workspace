"""Media census for the five products (ids, alt, urls) - shapes the audit tool."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
PRODUCTS = {"pack_straight_copy": 7999863226419, "pack_plus_copy": 8003770712115,
            "plus_donor_live": 7988999553075, "flare_live": 7847409844275,
            "bootcut_live": 7844806590515}
Q = """
query($id:ID!,$cursor:String){ product(id:$id){ handle title
  media(first:100, after:$cursor){ pageInfo{hasNextPage endCursor}
    nodes{ id alt mediaContentType
      ... on MediaImage{ image{ url width height } }
      ... on Video{ sources{ url } }
      ... on ExternalVideo{ originUrl } } } } }
"""
res = {}
for name, pid in PRODUCTS.items():
    cur, nodes = None, []
    while True:
        d = gql(Q, {"id": "gid://shopify/Product/%d" % pid, "cursor": cur})["product"]
        m = d["media"]
        nodes.extend(m["nodes"])
        if not m["pageInfo"]["hasNextPage"]:
            break
        cur = m["pageInfo"]["endCursor"]
    alts = [(n["alt"] or "") for n in nodes]
    hal = [n for n in nodes if "halara" in (n["alt"] or "").lower()]
    res[name] = {"id": pid, "handle": d["handle"], "media": len(nodes),
                 "alt_blank": sum(1 for a in alts if not a.strip()),
                 "alt_halara": len(hal),
                 "distinct_alts": len(set(alts)),
                 "sample_alts": sorted(set(alts))[:10],
                 "nodes": nodes}
    print("%-20s %-4s media=%-4d alt_blank=%-4d alt_with_Halara=%-4d distinct_alts=%d"
          % (name, pid % 1000, len(nodes), res[name]["alt_blank"], len(hal), res[name]["distinct_alts"]))
    for a in res[name]["sample_alts"][:6]:
        print("      alt:", a[:110])
with open(os.path.join(OUT, "probe_media.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_media.json")
