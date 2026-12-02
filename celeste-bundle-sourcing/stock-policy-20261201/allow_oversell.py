# -*- coding: utf-8 -*-
"""Let the blocked leggings be bought: DENY -> CONTINUE on the 365 variants.

Owner, 2026-12-01: "fix stock so customers can purchase the those leggings".

The problem was NOT that stock is zero - 2,606 variants in this catalogue sit at
zero and sell perfectly well, because they are set to continue selling when out
of stock. The problem is 7 products still set to DENY: 264 of their variants are
already unbuyable, and in 5 of those products NOTHING can be bought at all. The
other 101 DENY variants still have stock and go dark the moment it runs out.

This sets inventoryPolicy to CONTINUE on every DENY variant, which is what the
other 54 live products already do. It does NOT invent stock numbers: the
quantities are left exactly as they are, including the negative ones, because
this is a dropshipping catalogue where the supplier fulfils and a resync from
AutoDS would overwrite any quantity written here anyway.

usage: python allow_oversell.py [--confirm] [--rollback <file>]
"""
import datetime, io, json, sys, time
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
Q = """query($cur:String){ products(first:50, after:$cur, query:"status:active", sortKey:TITLE){
  pageInfo{hasNextPage endCursor}
  nodes{ id legacyResourceId title
    variants(first:250){ nodes{ id legacyResourceId title availableForSale
      inventoryQuantity inventoryPolicy } } } } }"""
M = """mutation($pid:ID!,$vars:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$pid, variants:$vars){
    productVariants{ id inventoryPolicy } userErrors{ field message } } }"""


def catalog():
    cur, rows = None, []
    while True:
        d = mr_lib.gql(Q, {"cur": cur})
        rows += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["products"]["pageInfo"]["endCursor"]
    return rows


def push(pid, variants):
    for attempt in range(6):
        try:
            return mr_lib.gql(M, {"pid": pid, "vars": variants})["productVariantsBulkUpdate"]["userErrors"]
        except Exception as error:
            if "THROTTLED" in str(error) or "Throttled" in str(error):
                time.sleep(2 + attempt * 3)
                continue
            raise
    return [{"message": "throttled out"}]


if ROLLBACK:
    snap = json.load(io.open(sys.argv[sys.argv.index("--rollback") + 1], encoding="utf-8"))
    print("restoring inventoryPolicy on %d products" % len(snap["products"]))
    if not CONFIRM:
        raise SystemExit("DRY RUN - add --confirm")
    bad = []
    for r in snap["products"]:
        vars_ = [{"id": v["id"], "inventoryPolicy": v["inventoryPolicy"]} for v in r["variants"]]
        for j in range(0, len(vars_), 100):
            err = push(r["id"], vars_[j:j + 100])
            if err:
                bad.append((r["legacyResourceId"], err))
    print("restored, %d errors" % len(bad))
    raise SystemExit(1 if bad else 0)

rows = catalog()
targets = []
for r in rows:
    deny = [v for v in r["variants"]["nodes"] if v["inventoryPolicy"] == "DENY"]
    if deny:
        targets.append((r, deny))
n = sum(len(d) for _, d in targets)
blocked = sum(1 for _, d in targets for v in d if not v["availableForSale"])
print("%d ACTIVE products; %d carry DENY variants" % (len(rows), len(targets)))
print("DENY variants: %d  (%d of them unbuyable right now)" % (n, blocked))
for r, d in targets:
    print("   %-14s %-44s DENY=%-4d unbuyable=%d"
          % (r["legacyResourceId"], r["title"][:44], len(d),
             sum(1 for v in d if not v["availableForSale"])))
snap = {"capturedUtc": STAMP, "change": "inventoryPolicy DENY -> CONTINUE",
        "products": [{"id": r["id"], "legacyResourceId": r["legacyResourceId"], "title": r["title"],
                      "variants": [{"id": v["id"], "legacyResourceId": v["legacyResourceId"],
                                    "inventoryPolicy": v["inventoryPolicy"],
                                    "inventoryQuantity": v["inventoryQuantity"]} for v in d]}
                     for r, d in targets]}
io.open("policy-rollback-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(
    json.dumps(snap, indent=1) + "\n")
print("snapshot: policy-rollback-%s.json" % STAMP)
if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to set %d variants to CONTINUE" % n)
    raise SystemExit(0)

bad = []
for r, d in targets:
    vars_ = [{"id": v["id"], "inventoryPolicy": "CONTINUE"} for v in d]
    for j in range(0, len(vars_), 100):
        err = push(r["id"], vars_[j:j + 100])
        if err:
            bad.append((r["legacyResourceId"], err))
    print("   %s done" % r["title"][:44])
print("")
print("errors: %d" % len(bad))

after = catalog()
still_deny = sum(1 for r in after for v in r["variants"]["nodes"] if v["inventoryPolicy"] == "DENY")
not_sellable = [(r["legacyResourceId"], r["title"], v["legacyResourceId"])
                for r in after for v in r["variants"]["nodes"] if not v["availableForSale"]]
print("DENY variants remaining: %d" % still_deny)
print("variants still not sellable: %d" % len(not_sellable))
for x in not_sellable[:10]:
    print("   %s" % (x,))
io.open("policy-after-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(json.dumps(
    {"denyRemaining": still_deny, "notSellable": not_sellable[:100], "errors": bad}, indent=1) + "\n")
raise SystemExit(1 if (bad or still_deny or not_sellable) else 0)
