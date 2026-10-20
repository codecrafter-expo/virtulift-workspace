# -*- coding: utf-8 -*-
"""Is the draft duplicate reachable on the preview theme? (expected: it is not)"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import urllib.request, urllib.error  # noqa: E402

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) CelesteQA/1.0 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
THEME = 146535022643
for label, url in [
    ("duplicate, preview theme",
     "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
     "?preview_theme_id=%d&no_popup=1" % THEME),
    ("source + ?view=square-hero",
     "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95"
     "?preview_theme_id=%d&view=square-hero&no_popup=1" % THEME),
]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print("%-28s HTTP %s  %d bytes" % (label, r.status, len(r.read())))
    except urllib.error.HTTPError as e:
        print("%-28s HTTP %s" % (label, e.code))
