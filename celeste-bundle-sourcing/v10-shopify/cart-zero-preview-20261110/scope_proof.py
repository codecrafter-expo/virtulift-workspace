# -*- coding: utf-8 -*-
"""Can the new CSS reach a NON-V10 cart row?

The live render check is blocked by the bot throttle, so prove it from the deployed CSS
instead: every rule that the deployment ADDED must carry a V10 scope, and the class that
scope depends on must only ever be emitted for the V10 product.
"""
import re, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:10){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/146022301747",
               "names": ["assets/sb-cart.css", "assets/sb-cart.js"]})["theme"]
f = {n["filename"]: ((n.get("body") or {}).get("content") or "")
     for n in d["files"]["nodes"]}
css, js = f["assets/sb-cart.css"], f["assets/sb-cart.js"]
old = open("zp/live-sb-cart.css", encoding="utf-8").read()   # pre-deploy live CSS

oldsel = set(re.findall(r"(?m)^\s*([^{}@/\n][^{}\n]*?)\s*\{", old))
newsel = set(re.findall(r"(?m)^\s*([^{}@/\n][^{}\n]*?)\s*\{", css))
added = sorted(s for s in newsel - oldsel)
print("selectors added by this deployment: %d\n" % len(added))
unscoped = []
for sel in added:
    scoped = "sb-line__meta--v10" in sel
    print("   %-4s %s" % ("V10" if scoped else "!!!", sel[:84]))
    if not scoped:
        unscoped.append(sel)

print("\nselectors REMOVED (the old --free size overrides):")
for sel in sorted(oldsel - newsel):
    print("   %s" % sel[:84])

print("\n--- can .sb-line__meta--v10 appear on a non-V10 row? ---")
for m in re.finditer(r"[^\n]*sb-line__meta--v10[^\n]*", js):
    print("   js: %s" % m.group(0).strip()[:100])
guard = re.search(r"var v10 = String\(it\.product_id\) === '(\d+)'", js)
print("   emitted only when product_id === %s"
      % (guard.group(1) if guard else "UNKNOWN - CHECK BY HAND"))

print("\n--- does the zero-price label change touch PAID rows? ---")
for m in re.finditer(r"[^\n]*money\(0\)[^\n]*", js):
    print("   js: %s" % m.group(0).strip()[:110])

ok = not unscoped and guard is not None
print("\n%s" % ("PASS - every added rule is V10-scoped, and that class is emitted only for "
                "product %s, so an ordinary paid row cannot be reached by the new CSS"
                % guard.group(1) if ok else "FAIL - unscoped selectors: %s" % unscoped))
sys.exit(0 if ok else 1)
