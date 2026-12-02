# -*- coding: utf-8 -*-
"""Draft everything except the Celeste leggings and the five named pack products.

Owner's rule (2026-12-01), the "five + all Celeste leggings" reading:
  KEEP  every non-Gymshark product whose title or product type says "legging",
        which includes the five named pack/pair products and the V10.0 landing
        page product the storefront actually sells
  DRAFT everything else that is currently ACTIVE - all 168 Gymshark products,
        and the Celeste tanks, bras, dresses, pants, shorts and bikers

Only ACTIVE products are touched. UNLISTED and DRAFT products are left exactly as
they are, which is what keeps the two UltraSculpt sports bras and the pack page
out of this.

Every product's prior status is written to a rollback file BEFORE anything moves,
and --rollback puts them back from it.

usage: python prune_catalog.py [--confirm] [--rollback <file>]
"""
import datetime, io, json, re, sys, time
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

Q = """query($cur:String){ products(first:250, after:$cur, sortKey:TITLE){
  pageInfo{hasNextPage endCursor}
  nodes{ id legacyResourceId title handle status vendor productType totalInventory tags } } }"""
M = """mutation($input:ProductInput!){ productUpdate(input:$input){
  product{ id status } userErrors{ field message } } }"""


def catalog():
    cur, rows = None, []
    while True:
        d = mr_lib.gql(Q, {"cur": cur})
        rows += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["products"]["pageInfo"]["endCursor"]
    return rows


def norm(t):
    return re.sub(r"\s+", " ", (t or "").replace("\u2122", "").replace("\u2019", "'")).strip().lower()


def is_gymshark(r):
    return (r["vendor"] or "").strip().lower() == "gymshark"


def is_legging(r):
    return "legging" in norm(r["title"]) or "legging" in norm(r.get("productType"))


def keep(r):
    return is_legging(r) and not is_gymshark(r)


def set_status(pid, status):
    for attempt in range(6):
        try:
            res = mr_lib.gql(M, {"input": {"id": pid, "status": status}})["productUpdate"]
            if res["userErrors"]:
                return res["userErrors"]
            return None
        except Exception as error:
            if "THROTTLED" in str(error) or "Throttled" in str(error):
                time.sleep(2 + attempt * 3)
                continue
            raise
    return [{"message": "throttled out"}]


if ROLLBACK:
    path = sys.argv[sys.argv.index("--rollback") + 1]
    snap = json.load(io.open(path, encoding="utf-8"))
    targets = [r for r in snap["products"] if r["status"] != "DRAFT"]
    print("restoring %d products from %s" % (len(targets), path))
    if not CONFIRM:
        raise SystemExit("DRY RUN - add --confirm")
    bad = []
    for i, r in enumerate(targets, 1):
        err = set_status(r["id"], r["status"])
        if err:
            bad.append((r["legacyResourceId"], err))
        if i % 50 == 0:
            print("   %d/%d" % (i, len(targets)))
    print("restored, %d errors" % len(bad))
    raise SystemExit(1 if bad else 0)

rows = catalog()
active = [r for r in rows if r["status"] == "ACTIVE"]
keepers = [r for r in active if keep(r)]
drafts = [r for r in active if not keep(r)]
print("%d products: %d ACTIVE, %d other (untouched)" % (len(rows), len(active), len(rows) - len(active)))
print("   keep   %d  (Celeste leggings, incl. the five and V10.0)" % len(keepers))
print("   draft  %d  (Gymshark %d, Celeste %d)"
      % (len(drafts), sum(1 for r in drafts if is_gymshark(r)),
         sum(1 for r in drafts if not is_gymshark(r))))

# Guard rails: these must never end up drafted by this run.
MUST_KEEP = {"8057659490355": "the V10.0 landing page",
             "8082323996723": "...Tummy Control Leggings (named)",
             "8063828328499": "- 2 Pair (named)", "8082244010035": "- 3 Pair (named)",
             "8063827378227": "- 4 Pair (named)", "8063827443763": "- 6 Pair (named)",
             "7990595289139": "B1G1F pocket legging", "8020789329971": "B1G1F pocket legging"}
drafting_ids = {r["legacyResourceId"] for r in drafts}
violations = [(pid, why) for pid, why in MUST_KEEP.items() if pid in drafting_ids]
assert not violations, violations
print("   guard: all %d must-keep products are on the keep side" % len(MUST_KEEP))

snap = {"capturedUtc": STAMP, "rule": "keep non-Gymshark leggings; draft the rest of ACTIVE",
        "products": [{"id": r["id"], "legacyResourceId": r["legacyResourceId"],
                      "title": r["title"], "status": r["status"], "vendor": r["vendor"],
                      "willDraft": r in drafts} for r in rows]}
io.open("rollback-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(
    json.dumps(snap, indent=1) + "\n")
io.open("keep-list-%s.txt" % STAMP, "w", encoding="utf-8", newline="\n").write(
    "\n".join("%-14s %-9s %s" % (r["legacyResourceId"], r["vendor"][:9], r["title"])
              for r in sorted(keepers, key=lambda r: norm(r["title"]))) + "\n")
print("   snapshot: rollback-%s.json" % STAMP)

if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to draft %d products" % len(drafts))
    raise SystemExit(0)

bad = []
for i, r in enumerate(drafts, 1):
    err = set_status(r["id"], "DRAFT")
    if err:
        bad.append((r["legacyResourceId"], r["title"], err))
    if i % 50 == 0 or i == len(drafts):
        print("   drafted %d/%d" % (i, len(drafts)))
print("")
print("errors: %d" % len(bad))
for b in bad[:10]:
    print("   %s %s %s" % b)

after = catalog()
st = {}
for r in after:
    st[r["status"]] = st.get(r["status"], 0) + 1
print("")
print("after: %s" % st)
still_active = {r["legacyResourceId"] for r in after if r["status"] == "ACTIVE"}
missing = [(pid, why) for pid, why in MUST_KEEP.items() if pid not in still_active]
print("must-keep still ACTIVE: %d/%d" % (len(MUST_KEEP) - len(missing), len(MUST_KEEP)))
for m in missing:
    print("   *** %s %s" % m)
io.open("after-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(json.dumps(
    {"statusCounts": st, "keptActive": len(still_active), "errors": bad,
     "mustKeepMissing": missing}, indent=1) + "\n")
raise SystemExit(1 if (bad or missing) else 0)
