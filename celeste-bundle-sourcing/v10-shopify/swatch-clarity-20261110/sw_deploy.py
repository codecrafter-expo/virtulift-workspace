# -*- coding: utf-8 -*-
"""Apply border:0 to the live clx-v10-presets.css and upload only that asset.

The edit is made to the FRESHLY downloaded live file, not by shipping the package copy,
so any unrelated live change in that file is preserved. The replacement is scoped to the
one target rule rather than done file-wide, in case the same declaration appears elsewhere.
"""
import hashlib, json, os, re, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\swatch-clarity-20261110")
MAIN, FILE = "146022301747", "assets/clx-v10-presets.css"
TARGET = ".clx-v10 .v10-preset-swatches i"
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){ role
  files(filenames:$names, first:5){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()


def fetch():
    d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN,
                   "names": [FILE]})["theme"]
    return d["role"], (d["files"]["nodes"][0].get("body") or {}).get("content") or ""


role, live = fetch()
if role != "MAIN":
    raise SystemExit("REFUSED: role is %s" % role)
BEFORE_MD5 = md5(live)
print("live before: %d chars  md5=%s" % (len(live), BEFORE_MD5))
print("'border:1px solid #0002' occurrences in whole file: %d"
      % live.count("border:1px solid #0002"))

# edit ONLY inside the target rule
pat = re.compile(re.escape(TARGET) + r"\s*\{[^}]*\}")
m = pat.search(live)
if not m:
    raise SystemExit("REFUSED: target selector not found")
if len(pat.findall(live)) != 1:
    raise SystemExit("REFUSED: target selector appears more than once")
rule = m.group(0)
if re.search(r"border\s*:\s*0\s*[;}]", rule):
    print("border:0 already applied - verifying only, nothing written")
    sys.exit(0)
new_rule, n = re.subn(r"border\s*:\s*1px\s+solid\s+#0002\s*;", "border:0;", rule)
if n != 1:
    raise SystemExit("REFUSED: expected exactly one border declaration, replaced %d" % n)
new = live[:m.start()] + new_rule + live[m.end():]

print("\n--- the rule, before and after ---")
print("  BEFORE { %s }" % " ".join(re.search(r"\{(.*)\}", rule, re.S).group(1).split()))
print("  AFTER  { %s }" % " ".join(re.search(r"\{(.*)\}", new_rule, re.S).group(1).split()))

import difflib
diff = [l for l in difflib.unified_diff(live.split("\n"), new.split("\n"),
                                        "live", "new", lineterm="", n=0)]
print("\n--- unified diff (%d lines) ---" % len(diff))
for l in diff:
    print("  %s" % l[:170])
changed = [l for l in diff if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
if len(changed) != 2:
    raise SystemExit("REFUSED: diff touches %d lines, expected 2" % len(changed))
if len(new) != len(live) - len("1px solid #0002") + len("0"):
    print("  (note: length delta %+d)" % (len(new) - len(live)))

role2, again = fetch()
if md5(again) != BEFORE_MD5 or role2 != "MAIN":
    raise SystemExit("REFUSED: the live file changed under us")
res = gql(UPSERT, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN,
                   "files": [{"filename": FILE,
                              "body": {"type": "TEXT", "value": new}}]})
if res["themeFilesUpsert"]["userErrors"]:
    raise SystemExit("REFUSED: %s" % json.dumps(res["themeFilesUpsert"]["userErrors"]))
print("\nwrote %s" % FILE)

for attempt in range(6):
    time.sleep(4)
    r3, back = fetch()
    if md5(back) == md5(new):
        print("read-back after %ds: MATCH  md5=%s  (%d chars)"
              % ((attempt + 1) * 4, md5(back), len(back)))
        print("active theme still %s (%s)" % (MAIN, r3))
        with open(os.path.join(PKG, "live-deployment-manifest.json"), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({
                "deployedUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "mainThemeId": MAIN, "role": r3, "file": FILE,
                "beforeMd5": BEFORE_MD5, "afterMd5": md5(back),
                "change": "%s { border:1px solid #0002 -> border:0 }" % TARGET}, indent=2) + "\n")
        print("manifest written")
        sys.exit(0)
sys.exit("read-back never converged")
