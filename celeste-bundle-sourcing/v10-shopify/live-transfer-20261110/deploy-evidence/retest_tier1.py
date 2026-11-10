# -*- coding: utf-8 -*-
"""Settle the 2-pair tier: is it a real pricing fault or a cold-session artifact?

The first run showed tiers 2 and 3 pricing correctly and tier 1 landing zero lines on an
HTTP 200 - the signature of a cart token that was not yet established, not of a pricing
rule. This warms the session on the product page first, captures the FULL add response,
and polls the cart instead of reading it once. Tier 1 runs three times; 2 and 3 run again
as controls.

Publishes for the test and returns V10 to DRAFT at the end unless every tier passes.
No order is placed. CelesteQAbot throughout.
"""
import http.cookiejar, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

PID, GID = "8057659490355", "gid://shopify/Product/8057659490355"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
BASE = "https://celestelamour.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
EXPECT = {1: 6495, 2: 11495, 3: 15995}

UPDATE = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ status } userErrors{ field message } } }"""
PUBS = "{ publications(first:20){ nodes{ id name } } }"
PUBLISH = """mutation($id:ID!,$input:[PublicationInput!]!){
  publishablePublish(id:$id, input:$input){ userErrors{ field message } } }"""
UNPUBLISH = """mutation($id:ID!,$input:[PublicationInput!]!){
  publishableUnpublish(id:$id, input:$input){ userErrors{ field message } } }"""
VARS = """query($id:ID!,$cur:String){ product(id:$id){ variants(first:100, after:$cur){
  nodes{ id availableForSale selectedOptions{ name value } }
  pageInfo{ hasNextPage endCursor } } } }"""


def op_new():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def req(op, path, data=None, raw=False):
    r = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    if data is not None:
        r.data = json.dumps(data).encode()
        r.add_header("Content-Type", "application/json")
    try:
        with op.open(r, timeout=60) as f:
            b = f.read().decode("utf-8", "replace")
            return f.getcode(), (b if raw else json.loads(b))
    except urllib.error.HTTPError as e:
        b = e.read().decode("utf-8", "replace")
        try:
            return e.code, (b if raw else json.loads(b))
        except Exception:
            return e.code, {"raw": b[:400]}


def variants():
    out, cur = [], None
    while True:
        v = gql(VARS, {"id": GID, "cur": cur})["product"]["variants"]
        out += v["nodes"]
        if not v["pageInfo"]["hasNextPage"]:
            return out
        cur = v["pageInfo"]["endCursor"]


def opt(v, n):
    return next((o["value"] for o in v["selectedOptions"] if o["name"] == n), "")


def run_tier(op, vs, tier, label):
    pool = [v for v in vs if v["availableForSale"]
            and opt(v, "Color") == "Black" and opt(v, "Length") == "7/8 Length"]
    pairs = [pool[i % len(pool)] for i in range(tier * 2)]
    bid = "v10qa-%d-%d" % (tier, int(time.time() * 1000))
    items = [{"id": int(v["id"].split("/")[-1]), "quantity": 1, "properties": {
        "_clx_v10_bundle": bid, "_clx_v10_tier": str(tier), "_clx_v10_slot": str(s),
        "_sb_set": bid, "_sb_pair": str(s + 1),
        "_sb_name": "UltraSculpt Leggings - Buy %d, Get %d FREE" % (tier, tier),
        "_sb_cmp": "6495"}} for s, v in enumerate(pairs)]

    code, body = req(op, "/cart/add.js", {"items": items})
    added = len(body.get("items", [])) if isinstance(body, dict) else 0
    rows, total, free = [], 0, 0
    for attempt in range(6):
        time.sleep(0.8 if attempt else 0.4)
        c, cart = req(op, "/cart.js")
        rows = [i for i in cart.get("items", [])
                if (i.get("properties") or {}).get("_clx_v10_bundle") == bid]
        total = sum(i["final_line_price"] for i in rows)
        free = sum(1 for i in rows if i["final_line_price"] == 0)
        if len(rows) == tier * 2 and total == EXPECT[tier]:
            break
    good = (code == 200 and len(rows) == tier * 2
            and total == EXPECT[tier] and free == tier)
    print("  %-22s add=%s added=%-2d lines=%-2d  $%7.2f (want $%7.2f)  free=%d  %s"
          % (label, code, added, len(rows), total / 100.0,
             EXPECT[tier] / 100.0, free, "PASS" if good else "FAIL"))
    if code != 200 or not rows:
        print("       add.js body: %s" % json.dumps(body)[:220])
    req(op, "/cart/clear.js")
    return {"tier": tier, "label": label, "addStatus": code, "addedByShopify": added,
            "lines": len(rows), "cents": total, "expected": EXPECT[tier],
            "free": free, "pass": good}


def revert():
    gql(UPDATE, {"p": {"id": GID, "status": "DRAFT"}})
    osp = next((p for p in gql(PUBS)["publications"]["nodes"]
                if p["name"] == "Online Store"), None)
    if osp:
        gql(UNPUBLISH, {"id": GID, "input": [{"publicationId": osp["id"]}]})


def main():
    gql(UPDATE, {"p": {"id": GID, "status": "ACTIVE"}})
    osp = next((p for p in gql(PUBS)["publications"]["nodes"]
                if p["name"] == "Online Store"), None)
    gql(PUBLISH, {"id": GID, "input": [{"publicationId": osp["id"]}]})
    print("published for the test")

    for i in range(12):
        c, _ = req(op_new(), "/products/%s.js" % HANDLE, raw=True)
        if c == 200:
            print("storefront serving after %ds\n" % (i * 5))
            break
        time.sleep(5)

    vs = variants()
    results = []
    # a WARM session: load the product page first, exactly as a shopper would
    for n in (1, 2, 3):
        op = op_new()
        req(op, "/products/%s" % HANDLE, raw=True)   # warm: sets the cart cookie
        req(op, "/cart.js")
        results.append(run_tier(op, vs, 1, "tier1 warm run %d" % n))
    for t in (2, 3):
        op = op_new()
        req(op, "/products/%s" % HANDLE, raw=True)
        req(op, "/cart.js")
        results.append(run_tier(op, vs, t, "tier%d control" % t))

    # and one COLD session for tier 1, to reproduce the original failure
    op = op_new()
    results.append(run_tier(op, vs, 1, "tier1 COLD (no warm-up)"))

    ok = all(r["pass"] for r in results)
    print("\nall passing: %s" % ok)
    if not ok:
        print("returning V10 to DRAFT")
        revert()
    else:
        print("V10 stays published")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tier1-retest.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"allPass": ok, "runs": results}, indent=2) + "\n")
    print("wrote %s" % p)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
