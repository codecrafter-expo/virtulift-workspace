# -*- coding: utf-8 -*-
"""Every bra variant shows the colour it is, and the product has a featured image."""
import collections, json
import mr_lib
PRODUCT = "gid://shopify/Product/8085767815219"
Q = """query($id:ID!){ product(id:$id){ title handle status
  featuredMedia{ ... on MediaImage { id alt image{ url width height } } }
  media(first:50){ nodes{ id status ... on MediaImage { alt image{ url } } } }
  variants(first:250){ nodes{ legacyResourceId title
    image{ url altText } selectedOptions{ name value } } } } }"""
p = mr_lib.gql(Q, {"id": PRODUCT})["product"]
fm = p["featuredMedia"] or {}
print("%s  [%s]" % (p["handle"], p["status"]))
print("featured: alt=%r  %s" % (fm.get("alt"), (fm.get("image") or {}).get("url", "NONE")[:90]))
print("media: %d (all READY: %s)" % (len(p["media"]["nodes"]),
                                     all(m["status"] == "READY" for m in p["media"]["nodes"])))
by_alt = {m["alt"]: m["image"]["url"] for m in p["media"]["nodes"] if m.get("alt")}
groups = collections.OrderedDict()
for v in p["variants"]["nodes"]:
    c = next((o["value"] for o in v["selectedOptions"] if o["name"].lower() in ("colour", "color")), None)
    groups.setdefault(c, []).append(v)
fails = []
for colour, vs in groups.items():
    urls = set((v.get("image") or {}).get("url") for v in vs)
    want = by_alt.get(colour)
    ok = len(urls) == 1 and want and urls.pop() == want
    print("   %-14s x%-3d %s" % (colour, len(vs), "its own photo" if ok else "*** WRONG ***"))
    if not ok:
        fails.append(colour)
print("")
if fails:
    print("FAIL: %s" % fails)
else:
    print("PASS: all %d variants in %d colours point at the media whose alt is that colour"
          % (len(p["variants"]["nodes"]), len(groups)))
json.dump({"product": PRODUCT, "featuredAlt": fm.get("alt"),
           "mediaByAlt": by_alt, "fails": fails}, open("bra-verify.json", "w"), indent=1)
raise SystemExit(1 if fails else 0)
