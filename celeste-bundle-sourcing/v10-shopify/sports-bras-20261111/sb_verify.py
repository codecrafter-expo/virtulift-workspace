# -*- coding: utf-8 -*-
"""Is after/ really the draft, and does the theme.js merge preserve live byte-for-byte?

Four after/ files do not match their declared md5. Establish whether that is line-ending
noise before trusting them. And theme.js is the one file the brief says to MERGE rather
than replace, so prove the live content survives as an exact prefix.
"""
import hashlib, json, os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\sports-bras-20261111")
spec = json.load(open(os.path.join(PKG, "DEPLOY-FILES.json"), encoding="utf-8"))
KEYS = spec["scopeKeys"]
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()
norm = lambda s: s.replace("\r\n", "\n").rstrip("\n \t")


def fetch(tid):
    d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/" + tid, "names": KEYS})["theme"]
    return {n["filename"]: ((n.get("body") or {}).get("content") or "")
            for n in d["files"]["nodes"]}


live, draft = fetch("146022301747"), fetch("147176914995")
print("=== after/ vs DRAFT, normalised ===")
allsame = True
for f in spec["files"]:
    k = f["key"]
    af = open(os.path.join(PKG, f["source"].replace("/", os.sep)),
              encoding="utf-8").read()
    dr = draft.get(k)
    same = dr is not None and norm(af) == norm(dr)
    exact = dr is not None and af == dr
    allsame = allsame and same
    print("  %-38s %-22s raw %+d bytes   declaredMd5 %s"
          % (k, "identical" if same else "*** DIFFERS ***",
             (len(af) - len(dr)) if dr is not None else 0,
             "matches draft" if md5(dr or "") == f["md5"] else "MISMATCH"))

print("\n=== theme.js merge: does live survive as an exact prefix? ===")
lv, dr = live["assets/theme.js"], draft["assets/theme.js"]
print("  live   : %7d chars  md5=%s" % (len(lv), md5(lv)))
print("  draft  : %7d chars  md5=%s" % (len(dr), md5(dr)))
print("  delta  : %+d chars (spec says %d bytes appended)"
      % (len(dr) - len(lv), spec["globalTracker"]["appendedBytes"]))
prefix = dr.startswith(lv)
print("  live content is an exact PREFIX of the draft: %s" % prefix)
if not prefix:
    n = next((i for i in range(min(len(lv), len(dr))) if lv[i] != dr[i]), None)
    print("  first divergence at char %s" % n)
    if n is not None:
        print("    live : %r" % lv[max(0, n-60):n+60])
        print("    draft: %r" % dr[max(0, n-60):n+60])
else:
    tail = dr[len(lv):]
    print("  appended block: %d chars" % len(tail))
    print("  --- first 400 chars of the appended tracker ---")
    print(tail[:400])

base = open(os.path.join(PKG, "sticky-footer", "before", "assets__theme.js"),
            encoding="utf-8").read() if os.path.exists(
    os.path.join(PKG, "sticky-footer", "before", "assets__theme.js")) else None
if base is not None:
    print("\n  declared baseline: %d chars md5=%s  == live? %s"
          % (len(base), md5(base), md5(base) == md5(lv)))
