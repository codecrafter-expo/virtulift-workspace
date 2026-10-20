# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
Q = """query($h:String!){ products(first:1, query:$h){ nodes{
 id title handle descriptionHtml
 metafields(first:60){ nodes{ namespace key type value } } } } }"""
for h in ["ultrasculpt-everyday-legging-b2g1f-49-95",
          "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"]:
    p = gql(Q, {"h": "handle:%s" % h})["products"]["nodes"][0]
    print("="*20, p["handle"], p["id"].split("/")[-1])
    for m in p["metafields"]["nodes"]:
        v = m["value"]
        if len(v) > 220: v = v[:220] + "...[%d]" % len(m["value"])
        print("  %s.%s (%s) = %s" % (m["namespace"], m["key"], m["type"], v.replace("\n"," ")))
