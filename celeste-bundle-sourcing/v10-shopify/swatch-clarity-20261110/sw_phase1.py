# -*- coding: utf-8 -*-
"""Back up live clx-v10-presets.css and show the rule to be changed."""
import hashlib, json, os, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\swatch-clarity-20261110")
FILE = "assets/clx-v10-presets.css"
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){ name role
  files(filenames:$names, first:5){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()

th = gql("{ themes(first:50){ nodes{ id name role } } }")["themes"]["nodes"]
main = [t for t in th if t["role"] == "MAIN"][0]
MAIN = main["id"].split("/")[-1]
print("MAIN %s  %s" % (MAIN, main["name"][:46]))
drf = next((t for t in th if t["id"].split("/")[-1] == "147176914995"), None)
print("reviewed draft 147176914995 role=%s" % (drf["role"] if drf else "ABSENT"))

d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN, "names": [FILE]})["theme"]
body = (d["files"]["nodes"][0].get("body") or {}).get("content") or ""
print("\n%s  %d chars  md5=%s" % (FILE, len(body), md5(body)))

stamp = time.strftime("%Y%m%d-%H%M%S")
rb = os.path.join(PKG, "rollback-live-" + stamp)
os.makedirs(rb, exist_ok=True)
with open(os.path.join(rb, "clx-v10-presets.css"), "w", encoding="utf-8",
          newline="\n") as f:
    f.write(body)
with open(os.path.join(rb, "ROLLBACK-MANIFEST.json"), "w", encoding="utf-8",
          newline="\n") as f:
    f.write(json.dumps({"capturedUtc": stamp, "mainThemeId": MAIN,
                        "role": main["role"],
                        "files": {FILE: {"md5": md5(body), "chars": len(body)}}},
                       indent=2) + "\n")
print("rollback -> %s" % rb)
with open("sw-live-before.css", "w", encoding="utf-8", newline="\n") as f:
    f.write(body)

print("\n=== every line mentioning v10-preset-swatches ===")
for i, ln in enumerate(body.split("\n"), 1):
    if "v10-preset-swatches" in ln:
        print("  L%-4d %s" % (i, ln.strip()[:150]))

TARGET = ".clx-v10 .v10-preset-swatches i"
print("\n=== occurrences of the target selector: %d ===" % body.count(TARGET))
import re
for m in re.finditer(re.escape(TARGET) + r"\s*\{([^}]*)\}", body):
    print("   { %s }" % " ".join(m.group(1).split()))
print("\n   border:0 already present in that rule: %s"
      % bool(re.search(re.escape(TARGET) + r"\s*\{[^}]*border\s*:\s*0\s*[;}]", body)))
