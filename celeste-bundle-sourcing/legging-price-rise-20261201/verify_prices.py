# -*- coding: utf-8 -*-
"""Did every variant move by exactly the intended amount, and did the exclusions hold?"""
import glob, io, json, sys
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402
SNAP = sorted(glob.glob("price-rollback-*.json"))[-1]
snap = json.load(io.open(SNAP, encoding="utf-8"))
BUMP, SPECIAL = snap["bump"], snap["special"]
Q = """query($cur:String){ products(first:100, after:$cur, query:"status:active", sortKey:TITLE){
  pageInfo{hasNextPage endCursor}
  nodes{ legacyResourceId title
    variants(first:250){ nodes{ legacyResourceId price compareAtPrice } } } } }"""
cur, rows = None, []
while True:
    d = mr_lib.gql(Q, {"cur": cur})
    rows += d["products"]["nodes"]
    if not d["products"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["products"]["pageInfo"]["endCursor"]
now = {v["legacyResourceId"]: v for r in rows for v in r["variants"]["nodes"]}
def money(x): return "%.2f" % (round(x * 100) / 100.0)
checked = moved = bad = 0
problems = []
for r in snap["products"]:
    for v in r["variants"]:
        cur_v = now.get(v["legacyResourceId"])
        if not cur_v:
            continue
        checked += 1
        d = round(float(SPECIAL[v["price"]]) - float(v["price"]), 2) if v["price"] in SPECIAL else BUMP
        want_p = money(float(v["price"]) + d)
        if cur_v["price"] != want_p:
            bad += 1
            problems.append((v["legacyResourceId"], "price", v["price"], cur_v["price"], want_p))
            continue
        moved += 1
        if v["compareAtPrice"]:
            want_c = money(float(v["compareAtPrice"]) + d)
            if cur_v["compareAtPrice"] != want_c:
                bad += 1
                problems.append((v["legacyResourceId"], "compareAt", v["compareAtPrice"],
                                 cur_v["compareAtPrice"], want_c))
print("checked %d variants: %d correct, %d wrong" % (checked, moved, bad))
for p in problems[:10]:
    print("   %s" % (p,))
print("")
EXPECT_SAME = {"8057659490355": "64.95"}
for pid, want in EXPECT_SAME.items():
    r = next((r for r in rows if r["legacyResourceId"] == pid), None)
    prices = sorted({v["price"] for v in r["variants"]["nodes"]}) if r else []
    print("V10 %s prices now %s  %s" % (pid, prices, "UNCHANGED" if prices == [want] else "*** MOVED"))
Q2 = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { legacyResourceId title status
  variants(first:5){ nodes{ price } } } } }"""
bras = mr_lib.gql(Q2, {"ids": ["gid://shopify/Product/8085767815219",
                               "gid://shopify/Product/8065744306227"]})["nodes"]
for b in bras:
    print("bra %s [%s] price %s" % (b["legacyResourceId"], b["status"],
                                    sorted({v["price"] for v in b["variants"]["nodes"]})))
io.open("verify-prices.json", "w", encoding="utf-8", newline="\n").write(json.dumps(
    {"checked": checked, "correct": moved, "wrong": bad, "problems": problems[:50]}, indent=1) + "\n")
print("")
print("PASS" if not bad else "FAIL")
