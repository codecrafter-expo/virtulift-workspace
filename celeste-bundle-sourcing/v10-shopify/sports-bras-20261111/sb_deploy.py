# -*- coding: utf-8 -*-
"""Phase 5: install the six reviewed keys on MAIN.

Uploads the DRAFT's exact bytes, which match every declared md5 in DEPLOY-FILES.json, so
live ends byte-identical to the reviewed draft and verification is a hash comparison
rather than a judgement call.

Order matters: the config snippet and section go up BEFORE the renderer that reads them,
and assets/sb-cart.js goes last. The old renderer keeps working until the final write
instead of a new renderer briefly running without its catalog.

theme.js is the one MERGE: live was proved to be an exact prefix of the draft with only
the 2061-char marked tracker appended, so every unrelated live byte is preserved.
"""
import hashlib, json, os, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\sports-bras-20261111")
MAIN, DRAFT = "146022301747", "147176914995"
spec = json.load(open(os.path.join(PKG, "DEPLOY-FILES.json"), encoding="utf-8"))
DECL = {f["key"]: f["md5"] for f in spec["files"]}
EXPECT_LIVE = {f["key"]: f.get("lastObservedLiveMd5") for f in spec["files"]}
ORDER = ["snippets/sb-bra-pack-config.liquid", "sections/sb-cart.liquid",
         "assets/sb-cart.css", "assets/theme.js",
         "sections/clx-square-pdp-v10.liquid", "assets/sb-cart.js"]
assert sorted(ORDER) == sorted(spec["scopeKeys"]), "order list != scope keys"
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){ role
  files(filenames:$names, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()


def fetch(tid):
    d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/" + tid,
                   "names": ORDER})["theme"]
    return d["role"], {n["filename"]: ((n.get("body") or {}).get("content") or "")
                       for n in d["files"]["nodes"]}


drole, draft = fetch(DRAFT)
if drole == "MAIN":
    raise SystemExit("REFUSED: draft is published")
for k in ORDER:
    if k not in draft:
        raise SystemExit("REFUSED: %s missing from the draft" % k)
    if md5(draft[k]) != DECL[k]:
        raise SystemExit("REFUSED: draft %s is %s, declared %s"
                         % (k, md5(draft[k]), DECL[k]))
print("all six draft files match their declared md5")

lrole, live = fetch(MAIN)
if lrole != "MAIN":
    raise SystemExit("REFUSED: destination role %s" % lrole)
for k in ORDER:
    exp = EXPECT_LIVE.get(k)
    if exp is None:
        if k in live:
            raise SystemExit("REFUSED: %s expected absent but exists live" % k)
    elif k not in live or md5(live[k]) != exp:
        raise SystemExit("REFUSED: live %s drifted (%s vs %s)"
                         % (k, md5(live.get(k, "")), exp))
if not draft["assets/theme.js"].startswith(live["assets/theme.js"]):
    raise SystemExit("REFUSED: live theme.js is not a prefix of the draft - "
                     "the tracker merge would lose live bytes")
print("live baselines re-confirmed; theme.js prefix re-proved\n")

installed = {}
for k in ORDER:
    res = gql(UPSERT, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN,
                       "files": [{"filename": k,
                                  "body": {"type": "TEXT", "value": draft[k]}}]})
    errs = res["themeFilesUpsert"]["userErrors"]
    if errs:
        raise SystemExit("REFUSED by Shopify on %s: %s" % (k, json.dumps(errs)))
    installed[k] = md5(draft[k])
    print("  wrote %-38s %s" % (k, installed[k]))
    time.sleep(2)

print()
for attempt in range(8):
    time.sleep(4)
    role2, back = fetch(MAIN)
    if all(k in back and md5(back[k]) == installed[k] for k in ORDER):
        print("read-back after %ds: ALL SIX MATCH" % ((attempt + 1) * 4))
        for k in ORDER:
            print("   %-38s %8d chars  %s" % (k, len(back[k]), md5(back[k])))
        print("\nactive theme still %s (%s)" % (MAIN, role2))
        if role2 != "MAIN":
            raise SystemExit("MAIN designation changed")
        with open(os.path.join(PKG, "live-deployment-manifest.json"), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({
                "deployedUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "mainThemeId": MAIN, "role": role2, "sourceDraft": DRAFT,
                "uploadOrder": ORDER, "installed": installed,
                "replaced": {k: v for k, v in EXPECT_LIVE.items() if v},
                "newKeys": [k for k, v in EXPECT_LIVE.items() if not v],
                "themeJsMerge": "live content preserved as exact prefix; "
                                "2061 chars of marked tracker appended"}, indent=2) + "\n")
        print("manifest written")
        sys.exit(0)
sys.exit("read-back never converged")
