# -*- coding: utf-8 -*-
"""Read-only: does the duplicate carry everything the PDP template needs?"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

SRC, DUP = 8020789329971, 8021324103731
Q = """query($id:ID!){ product(id:$id){ id title handle status templateSuffix onlineStoreUrl
  variantsCount{ count } mediaCount{ count }
  collections(first:15){ nodes{ handle } }
  resourcePublications(first:10){ nodes{ isPublished publication{ name } } }
  options{ name optionValues{ name } }
  metafields(first:80){ nodes{ namespace key value } } } }"""

out = {}
for label, pid in (("SOURCE", SRC), ("DUPLICATE", DUP)):
    p = gql(Q, {"id": "gid://shopify/Product/%d" % pid})["product"]
    out[label] = p
    mf = {"%s.%s" % (m["namespace"], m["key"]): m["value"] for m in p["metafields"]["nodes"]}
    print("\n=== %s %s" % (label, p["id"].split("/")[-1]))
    print("  title    %s" % p["title"])
    print("  handle   %s" % p["handle"])
    print("  status   %s   template=%r   onlineStoreUrl=%s"
          % (p["status"], p["templateSuffix"], bool(p["onlineStoreUrl"])))
    print("  variants %s   media %s" % (p["variantsCount"]["count"], p["mediaCount"]["count"]))
    print("  options  %s" % [(o["name"], len(o["optionValues"])) for o in p["options"]])
    print("  collections %s" % [c["handle"] for c in p["collections"]["nodes"]])
    print("  publications %s" % [(n["publication"]["name"], n["isPublished"])
                                 for n in p["resourcePublications"]["nodes"]])
    print("  metafields %d" % len(mf))
    for k in ("custom.pdp_rating", "custom.pdp_review_count", "custom.pdp_brand_name",
              "custom.pdp_title_override", "custom.offer_family", "custom.pdp_promo_text",
              "custom.pdp_source_slug", "descriptors.short_description"):
        v = mf.get(k, "<MISSING>")
        print("    %-32s %s" % (k, (v[:70] + "...") if len(v) > 70 else v))

a = {"%s.%s" % (m["namespace"], m["key"]) for m in out["SOURCE"]["metafields"]["nodes"]}
b = {"%s.%s" % (m["namespace"], m["key"]) for m in out["DUPLICATE"]["metafields"]["nodes"]}
print("\nmetafields on source but NOT on the duplicate: %s" % (sorted(a - b) or "none"))
print("metafields on the duplicate but not the source: %s" % (sorted(b - a) or "none"))
ca = {c["handle"] for c in out["SOURCE"]["collections"]["nodes"]}
cb = {c["handle"] for c in out["DUPLICATE"]["collections"]["nodes"]}
print("collections the duplicate is missing: %s" % (sorted(ca - cb) or "none"))
