# -*- coding: utf-8 -*-
"""Phase 1: discover MAIN afresh, back up the six scoped keys, reconcile every hash."""
import hashlib, json, os, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\sports-bras-20261111")
DRAFT = "147176914995"
spec = json.load(open(os.path.join(PKG, "DEPLOY-FILES.json"), encoding="utf-8"))
KEYS = spec["scopeKeys"]
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){ name role
  files(filenames:$names, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()
norm = lambda s: s.replace("\r\n", "\n").rstrip("\n \t")

th = gql("{ themes(first:50){ nodes{ id name role } } }")["themes"]["nodes"]
main = [t for t in th if t["role"] == "MAIN"][0]
MAIN = main["id"].split("/")[-1]
print("MAIN discovered afresh: %s  %s" % (MAIN, main["name"][:46]))
drf = next((t for t in th if t["id"].split("/")[-1] == DRAFT), None)
print("draft %s role=%s" % (DRAFT, drf["role"] if drf else "ABSENT"))
if not drf or drf["role"] == "MAIN":
    raise SystemExit("REFUSED: draft missing or published")


def fetch(tid):
    d = gql(READ, {"id": "gid://shopify/OnlineStoreTheme/" + tid, "names": KEYS})["theme"]
    return {n["filename"]: ((n.get("body") or {}).get("content") or "")
            for n in d["files"]["nodes"]}


live, draft = fetch(MAIN), fetch(DRAFT)
stamp = time.strftime("%Y%m%d-%H%M%S")
rb = os.path.join(PKG, "rollback-live-" + stamp)
man = {"capturedUtc": stamp, "mainThemeId": MAIN, "role": main["role"],
       "files": {}, "absentOnLive": []}
for k in KEYS:
    if k not in live:
        man["absentOnLive"].append(k)
        continue
    p = os.path.join(rb, k.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(live[k])
    man["files"][k] = {"md5": md5(live[k]), "chars": len(live[k])}
os.makedirs(rb, exist_ok=True)
with open(os.path.join(rb, "ROLLBACK-MANIFEST.json"), "w", encoding="utf-8",
          newline="\n") as f:
    f.write(json.dumps(man, indent=2) + "\n")
print("rollback -> %s" % rb)
print("   absent on live (new keys): %s" % (man["absentOnLive"] or "none"))

print("\n%-38s %-10s %-10s %-10s %-10s %s" % ("key", "LIVE now", "expected",
                                              "pkg after", "DRAFT", "state"))
print("-" * 112)
os.makedirs("sb", exist_ok=True)
issues = []
for f in spec["files"]:
    k = f["key"]
    lv = live.get(k)
    dr = draft.get(k)
    af = open(os.path.join(PKG, f["source"].replace("/", os.sep)),
              encoding="utf-8").read()
    open(os.path.join("sb", "after-" + os.path.basename(k)), "w", encoding="utf-8",
         newline="\n").write(af)
    if lv is not None:
        open(os.path.join("sb", "live-" + os.path.basename(k)), "w", encoding="utf-8",
             newline="\n").write(lv)
    lh = md5(lv) if lv is not None else "ABSENT"
    exp = f.get("lastObservedLiveMd5") or "(new)"
    state = "ok"
    if lv is None:
        state = "NEW key - will be created"
    elif md5(lv) == exp:
        state = "live matches expected baseline"
    elif norm(lv) == norm(af):
        state = "live ALREADY has the reviewed content"
    else:
        state = "*** LIVE DRIFTED from expected ***"
        issues.append(k)
    if dr is not None and md5(af) != md5(dr) and norm(af) != norm(dr):
        state += " | after != DRAFT"
        issues.append(k + " (after!=draft)")
    print("%-38s %-10s %-10s %-10s %-10s %s"
          % (k, lh[:8], exp[:8], md5(af)[:8], (md5(dr)[:8] if dr is not None else "-"),
             state))

print("\nissues: %s" % (issues or "none"))
json.dump({"main": MAIN, "rollback": rb, "issues": issues},
          open("sb-phase1.json", "w", encoding="utf-8"), indent=2)
