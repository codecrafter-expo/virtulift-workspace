# -*- coding: utf-8 -*-
"""Characterise the intermittent: Shopify accepts the add, then the lines are gone.

Run against the myshopify origin - celestelamour.com Cloudflare-challenges the bot UA
and returned 429s that looked like failures but were not results at all.

After every add this records the WHOLE cart, not just the bundle group, so if something
else is taking the lines out (an app, a Function, a gift sweep) it is visible rather than
inferred. Paced at 8s to stay under any throttle. No order is placed.
"""
import http.cookiejar, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

GID = "gid://shopify/Product/8057659490355"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
ORIGINS = ["https://5k20rb-1r.myshopify.com", "https://celestelamour.com"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
EXPECT = {1: 6495, 2: 11495, 3: 15995}
PLAN = [1, 1, 1, 1, 2, 2, 3, 3]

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


def fresh():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def hit(op, base, path, data=None, raw=False):
    r = urllib.request.Request(base + path, headers={"User-Agent": UA})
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
            return e.code, {"raw": b[:200]}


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

    base = None
    for o in ORIGINS:
        c, _ = hit(fresh(), o, "/products/%s.js" % HANDLE, raw=True)
        print("  %-36s product.js -> HTTP %s" % (o, c))
        if c == 200:
            base = o
            break
    if not base:
        revert()
        raise SystemExit("no origin served the product; reverted to DRAFT")
    print("using %s\n" % base)

    vs = variants()
    pool = [v for v in vs if v["availableForSale"]
            and opt(v, "Color") == "Black" and opt(v, "Length") == "7/8 Length"]
    runs = []
    for i, tier in enumerate(PLAN, 1):
        op = fresh()
        hit(op, base, "/products/%s" % HANDLE, raw=True)
        hit(op, base, "/cart.js")
        pairs = [pool[j % len(pool)] for j in range(tier * 2)]
        bid = "chx-%d-%d" % (tier, int(time.time() * 1000))
        items = [{"id": int(v["id"].split("/")[-1]), "quantity": 1, "properties": {
            "_clx_v10_bundle": bid, "_clx_v10_tier": str(tier),
            "_clx_v10_slot": str(s), "_sb_set": bid, "_sb_pair": str(s + 1),
            "_sb_name": "UltraSculpt Leggings - Buy %d, Get %d FREE" % (tier, tier),
            "_sb_cmp": "6495"}} for s, v in enumerate(pairs)]

        ac, ab = hit(op, base, "/cart/add.js", {"items": items})
        added = len(ab.get("items", [])) if isinstance(ab, dict) else 0
        time.sleep(1.2)
        cc, cart = hit(op, base, "/cart.js")
        allrows = cart.get("items", []) if isinstance(cart, dict) else []
        mine = [x for x in allrows
                if (x.get("properties") or {}).get("_clx_v10_bundle") == bid]
        total = sum(x["final_line_price"] for x in mine)
        free = sum(1 for x in mine if x["final_line_price"] == 0)
        good = ac == 200 and len(mine) == tier * 2 and total == EXPECT[tier] \
            and free == tier
        other = [(x.get("product_id"), x.get("quantity"),
                  x.get("final_line_price")) for x in allrows if x not in mine]
        runs.append({"n": i, "tier": tier, "add": ac, "added": added,
                     "mine": len(mine), "cents": total, "free": free,
                     "cartCount": cart.get("item_count") if isinstance(cart, dict) else None,
                     "otherLines": other, "pass": good})
        print("  %2d  tier%d  add=%-3s added=%d  mine=%-2d cart_count=%-2s "
              "$%7.2f free=%d  other=%s  %s"
              % (i, tier, ac, added, len(mine),
                 cart.get("item_count") if isinstance(cart, dict) else "?",
                 total / 100.0, free, other or "-", "PASS" if good else "FAIL"))
        hit(op, base, "/cart/clear.js")
        time.sleep(8)

    valid = [r for r in runs if r["add"] == 200]
    passed = [r for r in valid if r["pass"]]
    print("\nvalid attempts (add==200): %d   passed: %d" % (len(valid), len(passed)))
    by = {}
    for r in valid:
        by.setdefault(r["tier"], []).append(r["pass"])
    for t in sorted(by):
        print("   tier %d: %d/%d passed" % (t, sum(by[t]), len(by[t])))

    allgood = valid and all(r["pass"] for r in valid)
    print("\nreturning V10 to DRAFT (evidence gathering only)")
    revert()
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "intermittent-characterisation.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"origin": base, "allValidPassed": bool(allgood),
                            "runs": runs}, indent=2) + "\n")
    print("wrote %s" % p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
