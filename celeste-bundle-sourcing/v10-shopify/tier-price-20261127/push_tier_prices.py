# -*- coding: utf-8 -*-
"""V10 landing page: the 4-pair tier becomes $99.95 and the 6-pair tier $129.95.

The page and the money are two systems and both have to say the same thing:

  the discount Function (celeste-b2g1f-per-product/src/v10-bundles.mjs) decides
  what Shopify actually charges, and

  three theme files decide what the page shows AND what it will accept:
    snippets/clx-v10-source-part-2.liquid  the price printed on Add To Cart
    assets/clx-v10-offers.js               the spoken/announced price
    assets/clx-v10-cart.js                 the post-add verification total

clx-v10-cart.js refuses the bundle unless the real cart sums to its total, so a
theme that disagrees with the Function cannot sell at all - which is why this is
run immediately after the app version is released, not before.

usage: python mr_v10_price.py [--confirm]
"""
import datetime, io, json, os, sys
import mr_lib

LIVE = "146022301747"
CONFIRM = "--confirm" in sys.argv
PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\tier-price-20261127")

# (file, expected md5 as read this session, old text, new text)
EDITS = [
    ("snippets/clx-v10-source-part-2.liquid",
     "var amount = [6495,11495,15995][v10Count-1];",
     "var amount = [6495,9995,12995][v10Count-1];"),
    ("assets/clx-v10-offers.js",
     "const prices=[6495,11495,15995];",
     "const prices=[6495,9995,12995];"),
    ("assets/clx-v10-cart.js",
     "const totals = [6495, 11495, 15995];",
     "const totals = [6495, 9995, 12995];"),
]
NAMES = [e[0] for e in EDITS]
EXPECT = {
    "snippets/clx-v10-source-part-2.liquid": None,  # filled from this read
    "assets/clx-v10-offers.js": None,
    "assets/clx-v10-cart.js": None,
}

role = {str(t["id"]): t for t in mr_lib.themes()}.get(LIVE)
assert role and role["role"] == "MAIN", role
print("target %s role=%s (no theme is published by this)" % (LIVE, role["role"]))

cur = mr_lib.read_files(LIVE, NAMES)["files"]
payload = {}
for name, old, new in EDITS:
    body = cur[name]["content"]
    n = body.count(old)
    print("")
    print("%s  md5=%s  %d bytes" % (name, cur[name]["checksumMd5"], len(body)))
    if n == 0 and body.count(new) == 1:
        print("  already carries the new tiers - nothing to do")
        continue
    assert n == 1, "expected exactly one tier array, found %d" % n
    body2 = body.replace(old, new)
    assert len(body) - len(body2) == 1, "unexpected size change"  # 11495->9995
    assert "11495" not in body2 and "15995" not in body2
    payload[name] = body2
    print("  %s" % old)
    print("  -> %s" % new)

if not payload:
    raise SystemExit("nothing to write")
if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to write to the LIVE theme %s" % LIVE)
    raise SystemExit(0)

os.makedirs(PKG, exist_ok=True)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup = os.path.join(PKG, "live-backup-%s" % stamp)
os.makedirs(backup)
for name in payload:
    io.open(os.path.join(backup, name.replace("/", "__")), "w",
            encoding="utf-8", newline="").write(cur[name]["content"])
io.open(os.path.join(backup, "manifest.json"), "w", encoding="utf-8",
        newline="\n").write(json.dumps(
            {"capturedUtc": stamp, "liveTheme": LIVE,
             "before": {n: cur[n]["checksumMd5"] for n in payload},
             "rollback": "upsert each live__* file back to its path on %s" % LIVE},
            indent=2) + "\n")
print("")
print("rollback: %s" % backup)

for name, body in payload.items():
    res = mr_lib.upsert_text(LIVE, name, body)
    assert not res["userErrors"], res["userErrors"]
    print("  WROTE LIVE %s" % name)

ok = False
for _ in range(6):
    after = mr_lib.read_files(LIVE, list(payload))["files"]
    ok = all(after[n]["content"] == payload[n] for n in payload)
    if ok:
        break
print("")
for name in payload:
    print("  %-44s %s  %s" % (name, after[name]["checksumMd5"],
                              "identical" if after[name]["content"] == payload[name]
                              else "*** MISMATCH ***"))
io.open(os.path.join(PKG, "after-%s.json" % stamp), "w", encoding="utf-8",
        newline="\n").write(json.dumps(
            {"liveTheme": LIVE, "after": {n: after[n]["checksumMd5"] for n in payload},
             "ok": ok}, indent=2) + "\n")
print("")
print("LIVE: the V10 page now shows $99.95 (4 pairs) and $129.95 (6 pairs)"
      if ok else "MISMATCH - roll back from %s" % backup)
sys.exit(0 if ok else 1)
