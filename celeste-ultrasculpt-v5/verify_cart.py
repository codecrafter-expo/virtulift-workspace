"""Price a real V5 cart on the live storefront and check the bag against Shopify.

    python verify_cart.py                     # both offers
    python verify_cart.py --only b2g2f        # one, after the limiter has let go
    python verify_cart.py --host 5k20rb-1r.myshopify.com   # skip the custom-domain edge

Read-only on the store's data: it builds a cart in its own cookie session, reads
/cart.js, and clears the cart again. Nothing is ordered and nothing is saved.

Cloudflare throws a managed challenge at this UA after a short burst, so the calls are
spaced and the backoff climbs. If a run dies on a 429 part way through, re-run the
offer it did not reach with --only rather than hammering both, and try --host to reach
Shopify without the custom domain's edge in front.

There is no Storefront API fallback: every storefront access token on this store returns
null for `product(handle:)`, ACTIVE products included, so none of them can build a cart.
A new, properly scoped token would be needed, and /cart.js is the authoritative path
anyway - it is what the bag itself reads.

The point is docs/DISCOUNTS.md check #1. The theme labels a line FREE from its own
`_sb_free` property, which the picker writes before anything is priced; Shopify decides
which line it actually zeroes, and the two need not agree. A bag that shows the label on
one line and the $0.00 on another contradicts itself in front of the shopper. This posts
exactly the lines the picker posts - same properties, same order, one line of quantity 1
per pick - and prints both answers side by side.

The UA carries the CelesteQAbot tag because this loads the storefront, and an untagged
run lands in Shopify's sessions and add-to-cart counts as if a shopper did it.
"""
import json
import sys
import time
import urllib.error
import urllib.request

SHOP = "https://celestelamour.com"
BASE = [SHOP]  # mutable so --host can swap the origin without threading it through
UA = ("python-urllib/3 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
UNIT = 4995  # cents, every variant on both products
GAP = 6      # seconds between storefront calls, to stay under the challenge

# One real supplier pack per offer, Full Length / M, in rail order. The free flags are
# what the built section marks: rails after the paid count carry data-clx-isfree, so
# b1g1f frees rail 2 and b2g2f frees rails 3 and 4.
CASES = [
    {
        "key": "b1g1f",
        "title": "Buy 1 Get 1 Free",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0-bogo",
        "pack": "Black/Teal",
        "asin": "B0D6B1RTF4",
        "pack_size": "Small-Medium",
        "expect_total": 4995,
        "lines": [
            {"id": 45211748139059, "colour": "Black", "free": False},
            {"id": 45211749711923, "colour": "Teal", "free": True},
        ],
    },
    {
        "key": "b2g2f",
        "title": "Buy 2 Get 2 Free",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0",
        "pack": "Black/Dark Grey/Navy/Army Green",
        "asin": "B07XSL9HWL",
        "pack_size": "Small-Medium",
        "expect_total": 9990,
        "lines": [
            {"id": 45211358920755, "colour": "Black", "free": False},
            {"id": 45211360100403, "colour": "Carbon", "free": False},
            {"id": 45211359707187, "colour": "Midnight Navy", "free": True},
            {"id": 45211360886835, "colour": "Army Olive", "free": True},
        ],
    },
]

FAILURES = []


def fail(msg):
    FAILURES.append(msg)
    print("  FAIL  " + msg)


def ok(msg):
    print("  ok    " + msg)


class Session(object):
    """Just enough cookie jar to keep one cart across requests."""

    def __init__(self):
        self.cookies = {}
        self.calls = 0

    def call(self, path, body=None):
        if self.calls:
            time.sleep(GAP)
        self.calls += 1
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE[0] + path, data=data,
                                     method="POST" if data else "GET")
        req.add_header("User-Agent", UA)
        req.add_header("Accept", "application/json")
        if data:
            req.add_header("Content-Type", "application/json")
        if self.cookies:
            jar = "; ".join(k + "=" + v for k, v in self.cookies.items())
            req.add_header("Cookie", jar)
        for attempt in range(4):
            try:
                r = urllib.request.urlopen(req, timeout=30)
                for raw in r.headers.get_all("Set-Cookie") or []:
                    name, _, rest = raw.partition("=")
                    self.cookies[name.strip()] = rest.split(";")[0]
                out = json.loads(r.read().decode())
                r.close()
                return out
            except urllib.error.HTTPError as e:
                payload = e.read().decode("utf8", "replace")[:400]
                if e.code == 429 and attempt < 3:
                    wait = int(e.headers.get("retry-after") or 60) * (attempt + 1)
                    print("    429 on %s, waiting %ds" % (path, wait))
                    time.sleep(wait)
                    continue
                raise SystemExit(
                    "\n%s -> HTTP %s\n%s\n\nIf this is a 429 the storefront is rate "
                    "limiting the QA bot UA again. Do NOT drop the tag to get a 200: "
                    "an untagged run is counted as a real shopper."
                    % (path, e.code, payload))


def money(cents):
    return "$%.2f" % (cents / 100.0)


def props_of(item):
    return item.get("properties") or {}


def run(case):
    print("\n" + "=" * 72)
    print("%s  (%s)" % (case["title"], case["key"]))
    s = Session()
    s.call("/cart/clear.js", {})

    items = []
    for i, line in enumerate(case["lines"]):
        props = {
            "_sb_pair": str(i + 1),
            "_sb_offer": case["key"],
            "_sb_set": "verify-" + case["key"],
            "_sb_pack": case["pack"],
            "_sb_pack_size": case["pack_size"],
            "_sb_pack_asin": case["asin"],
        }
        if line["free"]:
            props["_sb_free"] = "1"
        items.append({"id": line["id"], "quantity": 1, "properties": props})

    s.call("/cart/add.js", {"items": items})
    cart = s.call("/cart.js")

    # ---- what the shopper is charged
    n = len(case["lines"])
    print("  %d lines of qty 1, %s each" % (n, money(UNIT)))
    print("  original %s   charged %s   discount %s"
          % (money(cart["original_total_price"]), money(cart["total_price"]),
             money(cart["total_discount"])))
    if cart["item_count"] != n:
        fail("cart holds %d items, expected %d - Shopify merged or dropped a line"
             % (cart["item_count"], n))
    if cart["total_price"] == case["expect_total"]:
        ok("total is %s, as the page promises" % money(case["expect_total"]))
    else:
        fail("total is %s, expected %s"
             % (money(cart["total_price"]), money(case["expect_total"])))

    # ---- which line the theme labels free, vs which line Shopify zeroed
    print("  line                           label    Shopify")
    for item in cart["items"]:
        p = props_of(item)
        final = item["final_line_price"]
        name = "%s %s" % (p.get("_sb_pair", "?"), item["variant_title"])
        print("  %-30s %-8s %s"
              % (name[:30], "FREE" if p.get("_sb_free") == "1" else "paid",
                 money(final) + ("  <- zeroed" if final == 0 else "")))

    labelled = sorted(props_of(i).get("_sb_pair") for i in cart["items"]
                      if props_of(i).get("_sb_free") == "1")
    zeroed = sorted(props_of(i).get("_sb_pair") for i in cart["items"]
                    if i["final_line_price"] == 0)
    if labelled == zeroed:
        ok("the FREE badge and the $0.00 are on the same lines (%s)"
           % ", ".join(zeroed))
    else:
        fail("the bag contradicts itself: labelled free %s, Shopify zeroed %s. sb-cart "
             "must render Shopify's final_line_price, not the _sb_free label."
             % (labelled or "none", zeroed or "none"))

    # ---- nothing else fired
    names = sorted({(d.get("discount_application") or {}).get("title")
                    or d.get("title") or "?"
                    for item in cart["items"]
                    for d in (item.get("line_level_discount_allocations") or [])})
    print("  discounts applied: %s" % (", ".join(names) or "none"))
    if len(names) == 1:
        ok("one discount only")
    elif not names:
        fail("no discount reached the lines at all")
    else:
        fail("%d discounts applied - check it is not stacking: %s" % (len(names), names))

    s.call("/cart/clear.js", {})
    print("  cart cleared")


def main():
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    if "--host" in sys.argv:
        host = sys.argv[sys.argv.index("--host") + 1]
        BASE[0] = host if host.startswith("http") else "https://" + host
    cases = [c for c in CASES if only in (None, c["key"])]
    if not cases:
        raise SystemExit("no such offer: %s" % only)
    print("pricing real carts on %s as CelesteQAbot" % BASE[0])
    for case in cases:
        run(case)
    print("\n" + "=" * 72)
    if FAILURES:
        print("%d FAILURE(S):" % len(FAILURES))
        for f in FAILURES:
            print("  - " + f)
        sys.exit(1)
    print("both offers price correctly and the bag agrees with Shopify")


if __name__ == "__main__":
    main()
