# -*- coding: utf-8 -*-
"""What colour is the cart photo's own background?

Decides the fix honestly: if the photo sits on white, clearing the thumbnail's beige makes
the letterbox vanish. If it sits on something else, the box should be squared to the asset
instead. CelesteQAbot UA per the store rule, even though this is the CDN.
"""
import io, sys, urllib.request
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from PIL import Image

q = """{ product(id:"gid://shopify/Product/8057659490355"){
  variants(first:3){ nodes{ title image{ url width height } } } } }"""
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
for v in gql(q)["product"]["variants"]["nodes"][:2]:
    url = v["image"]["url"]
    small = url.replace(".jpg", "_180x.jpg").replace(".png", "_180x.png")
    r = urllib.request.Request(small, headers={"User-Agent": UA})
    data = urllib.request.urlopen(r, timeout=60).read()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    corners = {"top-left": im.getpixel((2, 2)), "top-right": im.getpixel((w - 3, 2)),
               "bottom-left": im.getpixel((2, h - 3)),
               "bottom-right": im.getpixel((w - 3, h - 3)),
               "top-centre": im.getpixel((w // 2, 2)),
               "bottom-centre": im.getpixel((w // 2, h - 3))}
    print("%s  %dx%d" % (v["title"], w, h))
    for k, c in corners.items():
        print("    %-14s rgb%s%s" % (k, c, "   <- pure white" if c == (255, 255, 255) else ""))
    print("    thumbnail beige for comparison: rgb(243, 241, 236)\n")
