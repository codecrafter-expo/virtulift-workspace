# -*- coding: utf-8 -*-
"""Publish V10, prove Shopify's real prices, and revert at once if they are wrong.

    python publish_and_prove.py            # report only
    python publish_and_prove.py --write

Publishing and testing happen in ONE run so the exposure window is seconds, not minutes.
The product is in no collection and no navigation, so the only way to it is the direct
handle. If any tier's real Shopify subtotal is not the advertised price, the product goes
straight back to DRAFT before this script returns, and it says so.

No order is placed. Every storefront request goes out as CelesteQAbot.
"""
import argparse, http.cookiejar, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401  - tags every store request
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

PID = "8057659490355"
GID = "gid://shopify/Product/" + PID
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
BASE = "https://celestelamour.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
TIERS = [(1, 6495), (2, 11495), (3, 15995)]   # tier n -> expected cents for 2n pairs

READ = """query($id:ID!){ product(id:$id){ status publishedAt templateSuffix
  onlineStoreUrl
  resourcePublicationsV2(first:20){ nodes{ isPublished publication{ name } } } } }"""
UPDATE = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ id status } userErrors{ field message } } }"""
PUBS = "{ publications(first:20){ nodes{ id name } } }"
PUBLISH = """mutation($id:ID!,$input:[PublicationInput!]!){
  publishablePublish(id:$id, input:$input){ userErrors{ field message } } }"""
UNPUBLISH = """mutation($id:ID!,$input:[PublicationInput!]!){
  publishableUnpublish(id:$id, input:$input){ userErrors{ field message } } }"""
VARIANTS = """query($id:ID!,$cur:String){ product(id:$id){
  variants(first:100, after:$cur){ nodes{ id title price availableForSale
    selectedOptions{ name value } }
    pageInfo{ hasNextPage endCursor } } } }"""


def make_opener():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def call(op, path, data=None, tries=4):
    for n in range(tries):
        req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
        if data is not None:
            req.data = json.dumps(data).encode()
            req.add_header("Content-Type", "application/json")
        try:
            with op.open(req, timeout=60) as f:
                return f.getcode(), json.loads(f.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429 and n < tries - 1:
                time.sleep(4 * (n + 1))
                continue
            try:
                return e.code, json.loads(body)
            except Exception:
                return e.code, {"raw": body[:300]}
        except Exception as e:
            if n == tries - 1:
                raise
            time.sleep(3)
    return 0, {}


def product_state():
    return gql(READ, {"id": GID})["product"]


def all_variants():
    out, cur = [], None
    while True:
        v = gql(VARIANTS, {"id": GID, "cur": cur})["product"]["variants"]
        out += v["nodes"]
        if not v["pageInfo"]["hasNextPage"]:
            return out
        cur = v["pageInfo"]["endCursor"]


def pick(variants, n_pairs):
    """n_pairs available variants, Black / 7/8 Length, varying size where possible"""
    def opt(v, name):
        return next((o["value"] for o in v["selectedOptions"] if o["name"] == name), "")
    pool = [v for v in variants if v["availableForSale"]
            and opt(v, "Color") == "Black" and opt(v, "Length") == "7/8 Length"]
    if len(pool) < n_pairs:
        pool = [v for v in variants if v["availableForSale"]]
    chosen = []
    i = 0
    while len(chosen) < n_pairs and pool:
        chosen.append(pool[i % len(pool)])
        i += 1
    return chosen


def add_bundle(op, variants, tier):
    pairs = pick(variants, tier * 2)
    bid = "v10-qa-%d-%s" % (tier, int(time.time() * 1000))
    items = []
    for slot, v in enumerate(pairs):
        items.append({
            "id": int(v["id"].split("/")[-1]),
            "quantity": 1,
            "properties": {
                "_clx_v10_bundle": bid, "_clx_v10_tier": str(tier),
                "_clx_v10_slot": str(slot), "_sb_set": bid,
                "_sb_pair": str(slot + 1),
                "_sb_name": "UltraSculpt Leggings - Buy %d, Get %d FREE" % (tier, tier),
                "_sb_cmp": "6495",
            }})
    code, body = call(op, "/cart/add.js", {"items": items})
    return bid, code, body, pairs


def group_total(cart, bid):
    rows = [i for i in cart.get("items", [])
            if (i.get("properties") or {}).get("_clx_v10_bundle") == bid]
    return rows, sum(i["final_line_price"] for i in rows), \
        sum(1 for i in rows if i["final_line_price"] == 0)


def revert():
    gql(UPDATE, {"p": {"id": GID, "status": "DRAFT"}})
    pubs = gql(PUBS)["publications"]["nodes"]
    osp = next((p for p in pubs if p["name"] == "Online Store"), None)
    if osp:
        gql(UNPUBLISH, {"id": GID, "input": [{"publicationId": osp["id"]}]})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    before = product_state()
    print("BEFORE: status=%s publishedAt=%s template=%s"
          % (before["status"], before["publishedAt"], before["templateSuffix"]))
    print("        channels: %s"
          % [(p["publication"]["name"], p["isPublished"])
             for p in before["resourcePublicationsV2"]["nodes"]])
    if before["templateSuffix"] != "square-hero-v10":
        raise SystemExit("REFUSED: template is %r, not square-hero-v10"
                         % before["templateSuffix"])

    if not a.write:
        print("\nDRY RUN. nothing published.")
        return 0

    # ---- publish -----------------------------------------------------------
    r = gql(UPDATE, {"p": {"id": GID, "status": "ACTIVE"}})["productUpdate"]
    if r["userErrors"]:
        raise SystemExit("productUpdate: %s" % r["userErrors"])
    pubs = gql(PUBS)["publications"]["nodes"]
    osp = next((p for p in pubs if p["name"] == "Online Store"), None)
    if not osp:
        revert()
        raise SystemExit("REFUSED: no Online Store publication found")
    r = gql(PUBLISH, {"id": GID, "input": [{"publicationId": osp["id"]}]})
    if r["publishablePublish"]["userErrors"]:
        revert()
        raise SystemExit("publish: %s" % r["publishablePublish"]["userErrors"])
    after = product_state()
    print("\nPUBLISHED: status=%s url=%s" % (after["status"], after["onlineStoreUrl"]))

    # ---- wait for the storefront to serve it -------------------------------
    op = make_opener()
    url = "/products/%s" % HANDLE
    for i in range(12):
        try:
            req = urllib.request.Request(BASE + url + ".js",
                                         headers={"User-Agent": UA})
            with op.open(req, timeout=40) as f:
                if f.getcode() == 200:
                    print("storefront serving the product after %ds" % (i * 5))
                    break
        except Exception:
            pass
        time.sleep(5)

    variants = all_variants()
    avail = [v for v in variants if v["availableForSale"]]
    print("variants: %d total, %d available for sale" % (len(variants), len(avail)))

    # ---- prove each tier ---------------------------------------------------
    results, ok = [], True
    for tier, expect in TIERS:
        call(op, "/cart/clear.js")
        time.sleep(1)
        bid, code, body, pairs = add_bundle(op, variants, tier)
        time.sleep(1.5)
        c, cart = call(op, "/cart.js")
        rows, total, free = group_total(cart, bid)
        good = (code == 200 and len(rows) == tier * 2
                and total == expect and free == tier)
        if not good:
            ok = False
        results.append({"tier": tier, "pairs": tier * 2, "addStatus": code,
                        "expectedCents": expect, "actualCents": total,
                        "lines": len(rows), "freeLines": free, "pass": good,
                        "addError": None if code == 200 else body})
        print("\n  Buy %d Get %d FREE  (%d pairs)" % (tier, tier, tier * 2))
        print("    add.js            : HTTP %s" % code)
        if code != 200:
            print("    error             : %s" % json.dumps(body)[:160])
        print("    lines in group    : %d (want %d)" % (len(rows), tier * 2))
        print("    Shopify subtotal  : $%.2f   expected $%.2f   %s"
              % (total / 100.0, expect / 100.0, "MATCH" if total == expect else "WRONG"))
        print("    $0 lines          : %d (want %d)" % (free, tier))
        call(op, "/cart/clear.js")

    out = {"publishedForTest": True, "allTiersCorrect": ok, "tiers": results,
           "productUrl": BASE + url}
    if not ok:
        print("\n*** PRICING IS WRONG - returning V10 to DRAFT now ***")
        revert()
        st = product_state()
        out["revertedTo"] = st["status"]
        out["publishedAtAfterRevert"] = st["publishedAt"]
        print("    product status now: %s" % st["status"])
    else:
        print("\nAll three tiers charge the advertised price. V10 stays published.")

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pricing-proof.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, indent=2) + "\n")
    print("\nwrote %s" % p)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
