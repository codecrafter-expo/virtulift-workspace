# -*- coding: utf-8 -*-
"""Raise every remaining ACTIVE legging by $10, and the $20.95 variants to $44.95.

Owner, 2026-12-01: "keeping the price of [the V10 page] and ultrasculpt sports
bra the same please increase price of remaining active leggings by $10 and
increase the $20.95 to $44.95", and on the follow-up question, compare-at prices
move by the same amount so every product keeps the saving it advertises today.

EXCLUDED, deliberately:
  8057659490355  the V10.0 landing page product. Its price must stay $64.95:
                 the bundle Function asserts each line's unit price is exactly
                 BASE_USD = 64.95 and refuses the whole bundle otherwise, so a
                 price change here would stop that page selling.
  8085767815219  UltraSculpt Sports Bra  - both UNLISTED, so not in the ACTIVE
  8065744306227  UltraSculpt Sports Bras   set this walks in the first place.

Every variant's price and compareAtPrice are snapshotted before anything moves,
and --rollback restores them from that file.

usage: python raise_prices.py [--confirm] [--rollback <file>]
"""
import datetime, io, json, sys, time
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

EXCLUDE = {"8057659490355", "8085767815219", "8065744306227"}
BUMP = 10.00
SPECIAL = {"20.95": "44.95"}
CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

Q = """query($cur:String){ products(first:100, after:$cur, query:"status:active", sortKey:TITLE){
  pageInfo{hasNextPage endCursor}
  nodes{ id legacyResourceId title status
    variants(first:250){ nodes{ id legacyResourceId title price compareAtPrice } } } } }"""
M = """mutation($pid:ID!,$vars:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$pid, variants:$vars){
    productVariants{ id price compareAtPrice } userErrors{ field message } } }"""


def catalog():
    cur, rows = None, []
    while True:
        d = mr_lib.gql(Q, {"cur": cur})
        rows += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["products"]["pageInfo"]["endCursor"]
    return rows


def money(x):
    return "%.2f" % (round(x * 100) / 100.0)


def delta_for(price):
    if price in SPECIAL:
        return round(float(SPECIAL[price]) - float(price), 2)
    return BUMP


def push(pid, variants):
    for attempt in range(6):
        try:
            res = mr_lib.gql(M, {"pid": pid, "vars": variants})["productVariantsBulkUpdate"]
            return res["userErrors"]
        except Exception as error:
            if "THROTTLED" in str(error) or "Throttled" in str(error):
                time.sleep(2 + attempt * 3)
                continue
            raise
    return [{"message": "throttled out"}]


if ROLLBACK:
    path = sys.argv[sys.argv.index("--rollback") + 1]
    snap = json.load(io.open(path, encoding="utf-8"))
    print("restoring %d products from %s" % (len(snap["products"]), path))
    if not CONFIRM:
        raise SystemExit("DRY RUN - add --confirm")
    bad = []
    for i, r in enumerate(snap["products"], 1):
        vars_ = [{"id": v["id"], "price": v["price"],
                  **({"compareAtPrice": v["compareAtPrice"]} if v["compareAtPrice"] else {})}
                 for v in r["variants"]]
        err = push(r["id"], vars_)
        if err:
            bad.append((r["legacyResourceId"], err))
        if i % 10 == 0:
            print("   %d/%d" % (i, len(snap["products"])))
    print("restored, %d errors" % len(bad))
    raise SystemExit(1 if bad else 0)

rows = catalog()
targets = [r for r in rows if r["legacyResourceId"] not in EXCLUDE]
snap = {"capturedUtc": STAMP, "bump": BUMP, "special": SPECIAL, "excluded": sorted(EXCLUDE),
        "products": [{"id": r["id"], "legacyResourceId": r["legacyResourceId"], "title": r["title"],
                      "variants": [{"id": v["id"], "legacyResourceId": v["legacyResourceId"],
                                    "price": v["price"], "compareAtPrice": v["compareAtPrice"]}
                                   for v in r["variants"]["nodes"]]} for r in targets]}
io.open("price-rollback-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(
    json.dumps(snap, indent=1) + "\n")

plan, n_cmp, bad_cmp = [], 0, []
for r in targets:
    vars_ = []
    for v in r["variants"]["nodes"]:
        d = delta_for(v["price"])
        new_price = money(float(v["price"]) + d)
        entry = {"id": v["id"], "price": new_price}
        if v["compareAtPrice"]:
            new_cmp = money(float(v["compareAtPrice"]) + d)
            entry["compareAtPrice"] = new_cmp
            n_cmp += 1
            if float(new_cmp) <= float(new_price):
                bad_cmp.append((v["legacyResourceId"], new_price, new_cmp))
        vars_.append(entry)
    plan.append((r, vars_))

nv = sum(len(v) for _, v in plan)
print("ACTIVE %d; repricing %d products / %d variants (%d carry compare-at)"
      % (len(rows), len(plan), nv, n_cmp))
print("excluded: %s" % sorted(EXCLUDE))
specials = sum(1 for r in targets for v in r["variants"]["nodes"] if v["price"] in SPECIAL)
print("variants at $20.95 going to $44.95: %d" % specials)
if bad_cmp:
    print("compare-at would not exceed price on %d variants (sample %s)" % (len(bad_cmp), bad_cmp[:3]))
# The V10 base price is load-bearing for the bundle Function.
v10 = [r for r in rows if r["legacyResourceId"] == "8057659490355"]
print("V10 stays at: %s" % sorted({v["price"] for v in v10[0]["variants"]["nodes"]}) if v10 else "V10 not ACTIVE?")
print("snapshot: price-rollback-%s.json" % STAMP)

if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to reprice %d variants" % nv)
    raise SystemExit(0)

bad = []
for i, (r, vars_) in enumerate(plan, 1):
    for j in range(0, len(vars_), 100):
        err = push(r["id"], vars_[j:j + 100])
        if err:
            bad.append((r["legacyResourceId"], r["title"], err))
    if i % 10 == 0 or i == len(plan):
        print("   %d/%d products" % (i, len(plan)))
print("")
print("errors: %d" % len(bad))
for b in bad[:10]:
    print("   %s" % (b,))
io.open("price-after-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(
    json.dumps({"errors": bad, "variants": nv}, indent=1) + "\n")
raise SystemExit(1 if bad else 0)
