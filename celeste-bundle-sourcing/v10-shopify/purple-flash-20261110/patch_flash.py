# -*- coding: utf-8 -*-
"""The V10 PDP flashes the purple store shell. Close it, and close it for the family.

layout/theme.liquid suppresses the base theme's header group and lavender body before
first paint with <style id="hl-first-paint">, but only on templates whose SUFFIX appears
in the hardcoded hl_templates list. square-hero-v10 was never added, so the guard was
never emitted and the purple header + lavender body painted for as long as it takes to
parse 1.75MB of HTML - which is exactly the screenshot.

Proven rather than reasoned: the raw HTML of the V3 PDP contains the guard and the V10
PDP's does not, with everything else about the two pages the same.

Two changes:
  1. square-hero-v10 joins the list, which fixes the reported page.
  2. Any suffix CONTAINING 'square-hero' sets the shell too, so the next variant - a v11,
     a v12 - is covered the day it is created instead of flashing until someone notices.
     The file's own comment already records this list going stale as the thing that broke
     six page types in September; this stops the same list going stale again.

Deliberately NOT widened past that family. Being in hl_templates also applies the
hl-no-klaviyo block, which hides Klaviyo forms on mobile, so adding tc-pack and
best-seller-clone would quietly change a marketing surface the owner has not asked about.
Those are reported instead.
"""
import hashlib, json, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

GID = "gid://shopify/OnlineStoreTheme/146022301747"
NAME = "layout/theme.liquid"
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:5){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()


def fetch():
    d = gql(READ, {"id": GID, "names": [NAME]})["theme"]
    return (d["files"]["nodes"][0].get("body") or {}).get("content") or ""


src = fetch()
before = md5(src)
print("layout/theme.liquid  %d bytes  md5=%s" % (len(src), before))

OLD_LIST = ("{%- assign hl_templates = 'buy-2-get-1-free,canvas-sidebar,hl-bestsellers,"
            "offer,halara,hl-checkout,review,address,square-hero,square-hero-v2,"
            "square-hero-v3' | split: ',' -%}")
NEW_LIST = ("{%- assign hl_templates = 'buy-2-get-1-free,canvas-sidebar,hl-bestsellers,"
            "offer,halara,hl-checkout,review,address,square-hero,square-hero-v2,"
            "square-hero-v3,square-hero-v10' | split: ',' -%}")
assert src.count(OLD_LIST) == 1, "hl_templates line not found exactly once"
src = src.replace(OLD_LIST, NEW_LIST)

OLD_IF = """    {%- if hl_templates contains template.suffix -%}
      {%- assign hl_shell = true -%}
    {%- endif -%}"""
NEW_IF = """    {%- if hl_templates contains template.suffix -%}
      {%- assign hl_shell = true -%}
    {%- endif -%}
    {%- comment -%}
      And the same for every square-hero variant, named or not.

      2026-11-10: the V10 PDP flashed the purple store shell on every load. Its suffix,
      square-hero-v10, had never been added to the list above, so <style id="hl-first-paint">
      was not emitted and the Celeste header group and lavender body painted until the
      browser had parsed 1.75 MB of HTML and reached the in-section CSS that hides them.
      The V3 PDP, one line further up that list, was fine - same page, same markup.

      The list going stale is the SAME failure recorded in the comment above, which cost
      six page types in September. A list only covers what someone remembered to add, so
      this covers the family by shape: any suffix containing 'square-hero' gets the shell,
      and a future v11 is protected the day the template is created rather than whenever
      the flash is noticed. The named entry stays above so the set is still readable.
    {%- endcomment -%}
    {%- assign hl_suffix = template.suffix | default: '' -%}
    {%- if hl_suffix contains 'square-hero' -%}
      {%- assign hl_shell = true -%}
    {%- endif -%}"""
assert src.count(OLD_IF) == 1, "hl_shell branch not found exactly once"
src = src.replace(OLD_IF, NEW_IF)

print("installing            md5=%s" % md5(src))
if md5(fetch()) != before:
    raise SystemExit("REFUSED: theme.liquid changed since it was read")

res = gql(UPSERT, {"id": GID,
                   "files": [{"filename": NAME, "body": {"type": "TEXT", "value": src}}]})
if res["themeFilesUpsert"]["userErrors"]:
    raise SystemExit("REFUSED: %s" % json.dumps(res["themeFilesUpsert"]["userErrors"]))
print("wrote %s" % NAME)

for attempt in range(6):
    time.sleep(4)
    got = fetch()
    if md5(got) == md5(src):
        print("read-back after %ds: MATCHES" % ((attempt + 1) * 4))
        with open("live-header/layout__theme.liquid", "w", encoding="utf-8",
                  newline="\n") as f:
            f.write(got)
        sys.exit(0)
sys.exit("read-back never converged")
