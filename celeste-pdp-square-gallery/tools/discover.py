# -*- coding: utf-8 -*-
"""Read-only discovery: themes + the two products this build touches."""
import sys, json
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

HANDLES = [
    "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings",
    "ultrasculpt-everyday-legging-b2g1f-49-95",
]

print("=== THEMES ===")
t = gql("{ themes(first:30){ nodes{ id name role updatedAt } } }")["themes"]["nodes"]
for n in t:
    print("%-14s %-8s %s" % (n["id"].split("/")[-1], n["role"], n["name"]))

print("\n=== PRODUCTS ===")
q = """query($h:String!){ products(first:1, query:$h){ nodes{
  id title handle status templateSuffix totalInventory
  featuredMedia{ ... on MediaImage { image { url width height } } }
  media(first:30){ nodes{ ... on MediaImage { id image{ url width height } } mediaContentType } }
  options{ name values }
  variants(first:5){ nodes{ id title price compareAtPrice } }
} } }"""
for h in HANDLES:
    p = gql(q, {"h": "handle:%s" % h})["products"]["nodes"]
    if not p:
        print("MISSING %s" % h); continue
    p = p[0]
    print("\n%s" % p["handle"])
    print("  id=%s  status=%s  templateSuffix=%r" % (p["id"].split("/")[-1], p["status"], p["templateSuffix"]))
    print("  title=%s" % p["title"])
    print("  options=%s" % [(o["name"], len(o["values"])) for o in p["options"]])
    print("  media=%d" % len(p["media"]["nodes"]))
    for m in p["media"]["nodes"][:6]:
        im = m.get("image") or {}
        print("     %sx%s %s" % (im.get("width"), im.get("height"), (im.get("url") or "")[:95]))
    for v in p["variants"]["nodes"][:3]:
        print("     variant %s  %s / %s" % (v["title"], v["price"], v["compareAtPrice"]))
