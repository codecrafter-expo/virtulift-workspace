# -*- coding: utf-8 -*-
"""Attach each colour's hero image to that colour's variants, once the media is READY.

Split out of apply_square_gallery.py: productCreateMedia returns immediately but Shopify
processes the images asynchronously, and productVariantAppendMedia rejects media that is
still UPLOADED rather than READY ("Non-ready media cannot be attached to variants").
"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from square_sets import ALLOWED

PID = int(sys.argv[1]) if len(sys.argv) > 1 else 8021324103731
GID = "gid://shopify/Product/%d" % PID
Q = """query($id:ID!){ product(id:$id){
  media(first:250){ nodes{ id status ... on MediaImage { alt } } }
  variants(first:250){ nodes{ id selectedOptions{ name value }
    media(first:1){ nodes{ id } } } } } }"""
APPEND = """mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){
  productVariantAppendMedia(productId:$p, variantMedia:$v){
    productVariants{ id } userErrors{ field message } } }"""

for attempt in range(30):
    p = gql(Q, {"id": GID})["product"]
    pending = [m for m in p["media"]["nodes"] if m["status"] != "READY"]
    if not pending:
        break
    print("  %d media still processing..." % len(pending))
    time.sleep(10)

heroes = {}
for m in p["media"]["nodes"]:
    alt = m.get("alt") or ""
    for c in ALLOWED:
        if alt.startswith(c + " -") and c not in heroes:
            heroes[c] = m["id"]
print("heroes: %s" % {c: heroes.get(c, "MISSING") for c in ALLOWED})

todo = []
for v in p["variants"]["nodes"]:
    c = next((o["value"] for o in v["selectedOptions"] if o["name"].lower() == "color"), None)
    if c in heroes and not v["media"]["nodes"]:
        todo.append({"variantId": v["id"], "mediaIds": [heroes[c]]})
print("variants still without media: %d" % len(todo))

for i in range(0, len(todo), 50):
    part = todo[i:i + 50]
    r = gql(APPEND, {"p": GID, "v": part})["productVariantAppendMedia"]
    if r["userErrors"]:
        print("  errors: %s" % r["userErrors"][:3])
    else:
        print("  attached %d" % len(part))

p = gql(Q, {"id": GID})["product"]
missing = [v["id"] for v in p["variants"]["nodes"] if not v["media"]["nodes"]]
print("done. variants without media: %d" % len(missing))
