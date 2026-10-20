# -*- coding: utf-8 -*-
"""Read-only: download the two leggings review CSVs the PDP actually loads."""
import os, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) CelesteReviewPull/1.0 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
URLS = {
    "celeste_reviews_leggings.csv":
        "https://cdn.shopify.com/s/files/1/0670/5181/4963/files/celeste_reviews_leggings.csv?v=1780329702",
    "celeste_reviews_batch2_leggings_with_images.csv":
        "https://cdn.shopify.com/s/files/1/0670/5181/4963/files/celeste_reviews_batch2_leggings_with_images.csv?v=1780359350",
}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reviews")
os.makedirs(OUT, exist_ok=True)
for name, url in URLS.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    open(os.path.join(OUT, name), "wb").write(data)
    print("%8d  %s" % (len(data), name))
