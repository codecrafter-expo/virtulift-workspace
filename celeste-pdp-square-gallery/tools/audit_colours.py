# -*- coding: utf-8 -*-
"""Which colours exist, which have media, and which of that media is actually square?"""
import sys, collections, json
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PRODUCTS = {"SOURCE": 8020789329971, "DUPLICATE": 8021324103731}

MEDIA = """query($id:ID!,$c:String){ product(id:$id){
  media(first:250, after:$c){ pageInfo{ hasNextPage endCursor }
    nodes{ ... on MediaImage { id alt image{ url width height } } mediaContentType } } } }"""
VARIANTS = """query($id:ID!,$c:String){ product(id:$id){
  options{ name optionValues{ name } }
  metafields(first:10, keys:["custom.pdp_available_colors","custom.pdp_swatch_hex_map","custom.pdp_swatch_visible_limit"]){
    nodes{ key value } }
  variants(first:250, after:$c){ pageInfo{ hasNextPage endCursor }
    nodes{ id title selectedOptions{ name value }
      media(first:1){ nodes{ ... on MediaImage { id image{ width height } } } } } } } }"""


def page(q, gid, key):
    out, cur = [], None
    while True:
        d = gql(q, {"id": gid, "c": cur})["product"][key]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out, gql(q, {"id": gid, "c": None})["product"]
        cur = d["pageInfo"]["endCursor"]


for label, pid in PRODUCTS.items():
    gid = "gid://shopify/Product/%d" % pid
    media, _ = page(MEDIA, gid, "media")
    variants, meta = page(VARIANTS, gid, "variants")
    print("\n" + "=" * 70)
    print("%s %d   media=%d  variants=%d" % (label, pid, len(media), len(variants)))

    shapes = collections.Counter()
    for m in media:
        im = m.get("image") or {}
        if im.get("width"):
            r = round(float(im["width"]) / im["height"], 3)
            shapes["%sx%s (r=%s)" % (im["width"], im["height"], r)] += 1
    print("  media shapes:")
    for k, v in shapes.most_common(12):
        sq = "  <== SQUARE" if "r=1.0" in k else ""
        print("    %5d  %s%s" % (v, k, sq))

    colours = []
    for o in meta["options"]:
        if o["name"].lower() == "color":
            colours = [v["name"] for v in o["optionValues"]]
    print("  colour option values (%d): %s" % (len(colours), colours))

    mf = {m["key"]: m["value"] for m in meta["metafields"]["nodes"]}
    avail = json.loads(mf.get("custom.pdp_available_colors", "[]"))
    print("  custom.pdp_available_colors (%d): %s" % (len(avail), avail))
    print("  colours in the option but NOT in pdp_available_colors: %s"
          % sorted(set(colours) - set(avail)))
    print("  colours in pdp_available_colors but NOT an option: %s"
          % sorted(set(avail) - set(colours)))

    withmedia, square = set(), set()
    for v in variants:
        c = next((o["value"] for o in v["selectedOptions"] if o["name"].lower() == "color"), None)
        n = v["media"]["nodes"]
        if n and n[0].get("image"):
            withmedia.add(c)
            im = n[0]["image"]
            if im["width"] == im["height"]:
                square.add(c)
    print("  colours whose variants carry media (%d): %s" % (len(withmedia), sorted(withmedia)))
    print("  colours whose variant media is SQUARE (%d): %s" % (len(square), sorted(square)))
    print("  colours with NO variant media (%d): %s"
          % (len(set(colours) - withmedia), sorted(set(colours) - withmedia)))
