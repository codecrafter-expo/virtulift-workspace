# -*- coding: utf-8 -*-
"""What is still live, and is anything load-bearing broken?"""
import datetime, io, json, re, sys
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402
Q = """query($cur:String){ products(first:250, after:$cur, sortKey:TITLE){
  pageInfo{hasNextPage endCursor}
  nodes{ legacyResourceId id title handle status vendor productType } } }"""
cur, rows = None, []
while True:
    d = mr_lib.gql(Q, {"cur": cur})
    rows += d["products"]["nodes"]
    if not d["products"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["products"]["pageInfo"]["endCursor"]
st = {}
for r in rows:
    st[r["status"]] = st.get(r["status"], 0) + 1
print("catalogue now: %s" % st)
active = [r for r in rows if r["status"] == "ACTIVE"]
MUST = {"8057659490355": "V10.0 landing page", "8082323996723": "named: Leggings",
        "8063828328499": "named: 2 Pair", "8082244010035": "named: 3 Pair",
        "8063827378227": "named: 4 Pair", "8063827443763": "named: 6 Pair",
        "7990595289139": "B1G1F pocket legging", "8020789329971": "B1G1F pocket legging"}
ids = {r["legacyResourceId"] for r in active}
print("")
print("must-keep ACTIVE: %d/%d" % (sum(1 for k in MUST if k in ids), len(MUST)))
for k, why in MUST.items():
    print("   %-14s %-9s %s" % (k, "ACTIVE" if k in ids else "*** GONE", why))
print("")
leftovers = [r for r in active
             if (r["vendor"] or "").strip().lower() == "gymshark"
             or "gymshark" in (r["handle"] or "").lower()
             or "gymshark" in (r["title"] or "").lower()]
print("Gymshark-ish still ACTIVE: %d" % len(leftovers))
for r in leftovers:
    print("   %-14s %-40s %s" % (r["legacyResourceId"], r["title"][:40], r["handle"][:40]))
def norm(t): return re.sub(r"\s+", " ", (t or "").replace("\u2122", "").replace("\u2019", "'")).strip().lower()
nonleg = [r for r in active
          if "legging" not in norm(r["title"]) and "legging" not in norm(r.get("productType"))]
print("")
print("ACTIVE but not obviously a legging: %d" % len(nonleg))
for r in nonleg:
    print("   %-14s %-46s type=%s" % (r["legacyResourceId"], r["title"][:46], r.get("productType") or "-"))
unl = [r for r in rows if r["status"] == "UNLISTED"]
print("")
print("UNLISTED (untouched): %d, incl. the sports bras and the pack page" % len(unl))
for r in unl:
    if "bra" in norm(r["title"]) or "pack" in norm(r["title"]):
        print("   %-14s %-44s %s" % (r["legacyResourceId"], r["title"][:44], r["handle"][:36]))
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
io.open("verify-%s.json" % stamp, "w", encoding="utf-8", newline="\n").write(json.dumps(
    {"statusCounts": st, "activeCount": len(active),
     "mustKeepActive": {k: (k in ids) for k in MUST},
     "gymsharkStillActive": [r["legacyResourceId"] for r in leftovers],
     "active": [{"id": r["legacyResourceId"], "title": r["title"], "vendor": r["vendor"]}
                for r in sorted(active, key=lambda r: norm(r["title"]))]}, indent=1) + "\n")
print("")
print("PASS" if not leftovers and all(k in ids for k in MUST) else "LOOK AGAIN")
