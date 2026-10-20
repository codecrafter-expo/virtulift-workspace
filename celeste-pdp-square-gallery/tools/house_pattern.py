# -*- coding: utf-8 -*-
"""Read-only: how do the existing duplicated / unlisted products on this shop look?"""
import sys, json
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

IDS = [
    8020789329971,   # source: the everyday legging
    8009188376627,   # mix-and-match isolated copy (duplicated 2026-10-12)
    7999863226419,   # its source
]
HANDLES = ["ultrasculpt-high-rise-pocket-legging-packs"]  # the unlisted pack page

Q = """query($id:ID!){ product(id:$id){
  id title handle status templateSuffix totalInventory onlineStoreUrl
  variantsCount{ count } mediaCount{ count }
  collections(first:10){ nodes{ handle title } }
  resourcePublicationsCount{ count }
  resourcePublications(first:10){ nodes{ isPublished publication{ name } } } } }"""
QH = """query($q:String!){ products(first:1, query:$q){ nodes{ id } } }"""

ids = ["gid://shopify/Product/%d" % i for i in IDS]
for h in HANDLES:
    n = gql(QH, {"q": "handle:%s" % h})["products"]["nodes"]
    if n:
        ids.append(n[0]["id"])

for gid in ids:
    p = gql(Q, {"id": gid})["product"]
    if not p:
        print("MISSING %s" % gid); continue
    print("\n%s  %s" % (p["id"].split("/")[-1], p["title"][:60]))
    print("  handle=%s" % p["handle"])
    print("  status=%s  templateSuffix=%r  onlineStoreUrl=%s"
          % (p["status"], p["templateSuffix"], bool(p["onlineStoreUrl"])))
    print("  variants=%s  media=%s" % (p["variantsCount"]["count"], p["mediaCount"]["count"]))
    print("  collections=%s" % [c["handle"] for c in p["collections"]["nodes"]])
    print("  publications=%s" % [(n["publication"]["name"], n["isPublished"])
                                 for n in p["resourcePublications"]["nodes"]])
