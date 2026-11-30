# -*- coding: utf-8 -*-
"""Pull the 3-pack's media so the actual pictures can be looked at."""
import io, os, sys, urllib.request
sys.path.insert(0, "..")
import mr_lib
Q = """query{ product(id:"gid://shopify/Product/8065744306227"){
  media(first:30){ nodes{ ... on MediaImage { alt image{ url width height } } } } } }"""
UA = ("CelesteOps (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
for m in mr_lib.gql(Q, {})["product"]["media"]["nodes"]:
    url = m["image"]["url"]
    name = url.rsplit("/", 1)[-1].split("?")[0]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/*"})
    with urllib.request.urlopen(req, timeout=60) as r:
        io.open(name, "wb").write(r.read())
    print("%-28s %sx%s  alt=%r" % (name, m["image"]["width"], m["image"]["height"], m["alt"]))
