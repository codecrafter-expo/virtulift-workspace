# -*- coding: utf-8 -*-
"""Black Friday -> Winter Sale, in the PDP banner and the cart's bra card.

The banner is built from TWO settings, not one:

    <b>{sq_promo_offer}</b> <span>+</span> <b>{sq_promo_perk}</b>

and sq_promo_perk is already "Free Shipping". So the asked-for line,
"Winter Sale - Buy 1, Get 1 Free + Free Shipping", is reached by setting
sq_promo_offer to "Winter Sale - Buy 1, Get 1 Free" alone. Putting the whole
sentence in sq_promo_offer would render "+ Free Shipping" twice.

The bar is one line with nowrap, so an over-long message is CLIPPED rather than
wrapped (see snippets/clx-square-pdp-styles.liquid). The new wording is 12
characters SHORTER than the old, so it cannot clip where the old one fitted -
and it is measured on the rendered page afterwards anyway.

usage: python mr_winter_sale.py [--confirm] [--rollback]
"""
import datetime, io, json, os, sys
import mr_lib

LIVE = "146022301747"
CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing"
       r"\winter-sale-banner-20261213")

OLD_OFFER = "Early Black Friday Sale - Buy 1, Get 1 Free"
NEW_OFFER = "Winter Sale - Buy 1, Get 1 Free"
TEMPLATES = ["templates/product.square-hero-v10.json",
             "templates/product.square-hero-v3.json",
             "templates/product.square-hero-v2.json",
             "templates/product.square-hero.json"]
CART = "assets/sb-cart.js"
OLD_CART = '<span class="sb-bras__event">Black Friday</span>'
NEW_CART = '<span class="sb-bras__event">Winter Sale</span>'

a, b = (NEW_OFFER, OLD_OFFER) if ROLLBACK else (OLD_OFFER, NEW_OFFER)
ca, cb = (NEW_CART, OLD_CART) if ROLLBACK else (OLD_CART, NEW_CART)

names = TEMPLATES + [CART]
cur = mr_lib.read_files(LIVE, names)["files"]
payload = {}
for n in names:
    body = cur[n]["content"]
    old, new = (ca, cb) if n == CART else ('"sq_promo_offer": "%s"' % a,
                                           '"sq_promo_offer": "%s"' % b)
    count = body.count(old)
    print("%-44s md5=%s  occurrences=%d" % (n, cur[n]["checksumMd5"], count))
    if count == 0:
        if body.count(new):
            print("    already carries the new wording - skipping")
            continue
        raise SystemExit("    neither wording found in %s - stopping" % n)
    assert count == 1, "expected exactly 1, found %d" % count
    payload[n] = body.replace(old, new)
    print("    %r" % old[:70])
    print("    -> %r" % new[:70])

if not payload:
    raise SystemExit("nothing to write")
if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to write %d file(s) to LIVE theme %s" % (len(payload), LIVE))
    raise SystemExit(0)

role = {t["id"]: t for t in mr_lib.themes()}[LIVE]
assert role["role"] == "MAIN", role
os.makedirs(PKG, exist_ok=True)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup = os.path.join(PKG, "live-backup-%s" % stamp)
os.makedirs(backup)
for n in payload:
    io.open(os.path.join(backup, n.replace("/", "__")), "w",
            encoding="utf-8", newline="").write(cur[n]["content"])
io.open(os.path.join(backup, "manifest.json"), "w", encoding="utf-8", newline="\n").write(
    json.dumps({"capturedUtc": stamp, "liveTheme": LIVE,
                "before": {n: cur[n]["checksumMd5"] for n in payload}}, indent=2) + "\n")
print("")
print("rollback: %s" % backup)
for n, bodytext in payload.items():
    res = mr_lib.upsert_text(LIVE, n, bodytext)
    assert not res["userErrors"], res["userErrors"]
    print("  WROTE LIVE %s" % n)
ok = False
for _ in range(6):
    after = mr_lib.read_files(LIVE, list(payload))["files"]
    ok = all(after[n]["content"] == payload[n] for n in payload)
    if ok:
        break
print("")
for n in payload:
    print("  %-44s %s  %s" % (n, after[n]["checksumMd5"],
                              "identical" if after[n]["content"] == payload[n] else "*** MISMATCH ***"))
raise SystemExit(0 if ok else 1)
