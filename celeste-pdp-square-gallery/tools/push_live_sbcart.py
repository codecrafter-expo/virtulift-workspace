# -*- coding: utf-8 -*-
"""Apply the free-pair guard to the PUBLISHED theme's assets/sb-cart.js. Nothing else.

    python tools/push_live_sbcart.py            # diff only
    python tools/push_live_sbcart.py --write

Why this one is allowed to touch MAIN: the owner approved this change by name on
2026-10-20, after being shown that a bag holding only a free pair read Total $0.00 with a
$0.00 checkout. /cart renders sb-cart through `{% section 'sb-cart' %}`, which takes the
schema defaults, and `pricing_mode` defaults to 'offer' - the branch that zeroes a line on
its `_sb_free` flag alone. So the published store is exposed, not just the preview.

Scope discipline: ONLY the guard. The preview theme's copy also rewrites "Keep shopping"
to the last product viewed; that depends on the product page writing sessionStorage, which
live product pages do not, and it is a different change that was not approved.

The script reads MAIN, applies the two edits in memory, prints the diff, and refuses to
write if the diff touches anything beyond those two places. A backup of the live file is
written to backup/ first.
"""
import argparse, difflib, hashlib, io, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(HERE, "backup")
FILE = "assets/sb-cart.js"

MAIN_Q = "{ themes(first:10, roles:[MAIN]){ nodes{ id name } } }"
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
  files(first:5, filenames:$n){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""

ANCHOR_READ = "  function read(item) {"
PATCH_READ = """  /* read() judges one line at a time but has to know what else is in the bag to tell a
     free pair from an orphan, so the cart being painted is parked here for it. */
  var CART_NOW = null;

  function read(item) {"""

ANCHOR_PRICE = """    var effective = MODE === 'offer' && prop(item, '_sb_free') === '1'
      ? 0
      : item.final_price * qty;"""
PATCH_PRICE = """    /* A free pair is only free WITH the pair being paid for. Keying zero to the flag
       alone meant a bag holding just the free line priced at $0.00 and offered a $0.00
       checkout - seen 2026-10-20. The flag now has to be backed by a `_sb_pair: 1` line
       in the same set; an orphan falls back to its real price, so the worst case is a
       line that costs what it says rather than a cart that costs nothing. */
    var twinPaid = CART_NOW && (CART_NOW.items || []).some(function (x) {
      return prop(x, '_sb_set') === prop(item, '_sb_set') && prop(x, '_sb_pair') === '1';
    });
    var effective = MODE === 'offer' && prop(item, '_sb_free') === '1' && twinPaid
      ? 0
      : item.final_price * qty;"""

# CART_NOW has to be kept current wherever the painted cart is assigned. There are three
# of these - refresh, change and removeSet - and all three must set it, or a repaint after
# a removal would judge the free pair against a stale bag.
ASSIGN_OLD = "cart = c; paint();"
ASSIGN_NEW = "cart = c; CART_NOW = c; paint();"
ASSIGN_COUNT = 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    live = gql(MAIN_Q)["themes"]["nodes"][0]
    tid = live["id"].split("/")[-1]
    print("PUBLISHED theme: %s  %r" % (tid, live["name"]))

    t = gql(READ, {"id": live["id"], "n": [FILE]})["theme"]
    if t["role"] != "MAIN":
        raise SystemExit("REFUSED: %s is not the published theme" % tid)
    node = t["files"]["nodes"][0]
    before = node["body"]["content"]
    print("current %s: %d bytes  md5=%s"
          % (FILE, len(before.encode()), hashlib.md5(before.encode()).hexdigest()))

    if "twinPaid" in before:
        print("\nthe guard is already on the published theme. nothing to do.")
        return

    after = before
    for anchor, patch in [(ANCHOR_READ, PATCH_READ), (ANCHOR_PRICE, PATCH_PRICE)]:
        if before.count(anchor) != 1:
            raise SystemExit("REFUSED: expected exactly one %r, found %d"
                             % (anchor[:40], before.count(anchor)))
        after = after.replace(anchor, patch, 1)
    if after.count(ASSIGN_OLD) != ASSIGN_COUNT:
        raise SystemExit("REFUSED: expected %d of %r, found %d"
                         % (ASSIGN_COUNT, ASSIGN_OLD, after.count(ASSIGN_OLD)))
    after = after.replace(ASSIGN_OLD, ASSIGN_NEW)

    diff = list(difflib.unified_diff(before.split("\n"), after.split("\n"),
                                     "MAIN/" + FILE, "patched/" + FILE, lineterm="", n=2))
    print("\n".join(diff))

    removed = [l for l in diff if l.startswith("-") and not l.startswith("---")]
    allowed = ("-  function read(item) {",
               "-    var effective = MODE === 'offer' && prop(item, '_sb_free') === '1'",
               "-      ? 0",
               "-      : item.final_price * qty;")
    unexpected = [l for l in removed
                  if l not in allowed and "cart = c; paint();" not in l]
    if unexpected:
        raise SystemExit("REFUSED: the diff removes lines it should not:\n  %s"
                         % "\n  ".join(unexpected))
    print("\ndiff removes %d lines, all of them expected." % len(removed))

    os.makedirs(BACKUP, exist_ok=True)
    bk = os.path.join(BACKUP, "MAIN-%s__sb-cart.js.PRE-FREE-PAIR-GUARD" % tid)
    if not os.path.exists(bk):
        io.open(bk, "w", encoding="utf-8", newline="").write(before)
    print("backup -> %s" % os.path.relpath(bk, HERE))

    if not a.write:
        print("\nDRY RUN. nothing written to the published theme. re-run with --write")
        return

    r = gql(UPSERT, {"id": live["id"],
                     "files": [{"filename": FILE,
                                "body": {"type": "TEXT", "value": after}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("themeFilesUpsert: %s" % r["userErrors"])
    check = gql(READ, {"id": live["id"], "n": [FILE]})["theme"]["files"]["nodes"][0]
    now = check["body"]["content"]
    print("\nwritten. %d bytes  md5=%s  guard present: %s"
          % (len(now.encode()), hashlib.md5(now.encode()).hexdigest(), "twinPaid" in now))


if __name__ == "__main__":
    main()
