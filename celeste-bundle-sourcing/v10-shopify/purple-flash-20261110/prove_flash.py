# -*- coding: utf-8 -*-
"""Prove the cause, and find every sibling with the same gap.

The claim: the V10 PDP never emits <style id="hl-first-paint">, because its template
suffix is missing from hl_templates in layout/theme.liquid - so the base theme's purple
header group and lavender body paint until the in-section CSS catches up.
"""
import re, sys, urllib.request
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
HL = ('buy-2-get-1-free,canvas-sidebar,hl-bestsellers,offer,halara,hl-checkout,'
      'review,address,square-hero,square-hero-v2,square-hero-v3').split(",")


from playwright.sync_api import sync_playwright

_PW = sync_playwright().start()
_BR = _PW.chromium.launch()
_CTX = _BR.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                       has_touch=True)


def page(url):
    """Through a real browser: a plain urllib GET is challenged, a browser GET is not."""
    pg = _CTX.new_page()
    r = pg.goto(url, wait_until="commit", timeout=90000)   # the FIRST bytes, pre-script
    html = pg.content()
    code = r.status
    pg.close()
    return code, html


print("=== A. does the V10 page emit the pre-paint guard? ===")
for label, url in (
    ("V10 (suffix square-hero-v10)",
     "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"),
):
    code, html = page(url)
    has = 'id="hl-first-paint"' in html
    grp = html.count("shopify-section-group-header-group")
    print("  %-32s HTTP %s  hl-first-paint=%s  header-group refs=%d"
          % (label, code, "YES" if has else "NO  <-- THE BUG", grp))

print("\n=== B. every product template, and whether it is covered ===")
LIST = """query($id:ID!,$cur:String){ theme(id:$id){
  files(first:250, after:$cur){ nodes{ filename } pageInfo{ hasNextPage endCursor } } } }"""
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
GID = "gid://shopify/OnlineStoreTheme/146022301747"
cur, names = None, []
while True:
    d = gql(LIST, {"id": GID, "cur": cur})["theme"]
    names += [n["filename"] for n in d["files"]["nodes"]]
    if not d["files"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["files"]["pageInfo"]["endCursor"]
tpl = sorted(n for n in names if re.match(r"templates/(product|collection|page)\..+\.json$", n))
gaps = []
for i in range(0, len(tpl), 20):
    d = gql(READ, {"id": GID, "names": tpl[i:i + 20]})["theme"]
    for n in d["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        suffix = n["filename"].split(".", 1)[1].rsplit(".json", 1)[0]
        halara = bool(re.search(r'"type"\s*:\s*"(clx-|hl-)', c))
        covered = suffix in HL
        if halara and not covered:
            gaps.append(suffix)
        if halara or covered:
            print("  %-34s halara-chrome=%-5s in hl_templates=%-5s %s"
                  % (suffix, halara, covered, "<-- GAP" if halara and not covered else ""))
print("\nuncovered templates that render Halara chrome: %s" % (gaps or "none"))
