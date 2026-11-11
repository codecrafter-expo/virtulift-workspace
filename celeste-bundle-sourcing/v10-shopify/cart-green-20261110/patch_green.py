# -*- coding: utf-8 -*-
"""Match the bag's green to the V10 product page.

The V10 page renders #095946 - confirmed on the live page itself, not read off a
stylesheet: the promo bar, the add-to-bag button and the pair numbers all compute to it.
The bag was still on #244317, the older theme green.

Two literals carry every green in the bag:
  --sb-green: #244317  - the savings bar, "Keep shopping", the upsell label, the + ADD
                         button's border/text/hover, the free and save row figures, and
                         the CHECKOUT button (9 uses in all)
  #1C3512              - the CHECKOUT hover, and nothing else

The hover keeps the relationship the bag already had: #244317 -> #1C3512 is a x0.78
darkening, so #095946 darkens the same way to #074637 rather than being picked by eye.

The bag is one surface for the whole store, so this lands on every product's cart, not
only V10's. That is what "the green in the cart" means - there is only one cart.
"""
import hashlib, json, os, re, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

GID = "gid://shopify/OnlineStoreTheme/146022301747"
LIST = """query($id:ID!,$cur:String){ theme(id:$id){
  files(first:250, after:$cur){ nodes{ filename } pageInfo{ hasNextPage endCursor } } } }"""
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()

# --- does anything else on the theme define or hard-code the bag green? -------------
cur, names = None, []
while True:
    d = gql(LIST, {"id": GID, "cur": cur})["theme"]
    names += [n["filename"] for n in d["files"]["nodes"]]
    if not d["files"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["files"]["pageInfo"]["endCursor"]
cands = [n for n in names if n.endswith((".css", ".liquid", ".js"))]
print("sweeping %d theme files for --sb-green / #244317 in bag context..." % len(cands))
elsewhere = []
for i in range(0, len(cands), 20):
    d = gql(READ, {"id": GID, "names": cands[i:i + 20]})["theme"]
    for n in d["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        if "--sb-green" in c:
            elsewhere.append((n["filename"], c.count("--sb-green:"),
                              c.count("--sb-green")))
for fn, defs, uses in elsewhere:
    print("   %-28s %d definition(s), %d reference(s)" % (fn.split("/")[-1], defs, uses))
# Three surfaces declare their own --sb-green: the bag, the simple-BOGO PDP and the size
# chart. The bag redeclares its tokens on .sb-cart rather than inheriting them (see this
# file's own header), so the three are independent and changing the bag cannot reach the
# others. The request was the CART, so only the bag moves; the other two are left alone
# deliberately rather than swept along.
bag = [e for e in elsewhere if e[0].endswith("sb-cart.css")]
if len(bag) != 1 or bag[0][1] != 1:
    raise SystemExit("REFUSED: sb-cart.css does not define --sb-green exactly once")
print("   -> changing ONLY sb-cart.css; sb-pdp.css and sb-size-chart.css left as they are")

# --- patch ---------------------------------------------------------------------------
NAME = "assets/sb-cart.css"
d = gql(READ, {"id": GID, "names": [NAME]})["theme"]
css = (d["files"]["nodes"][0].get("body") or {}).get("content") or ""
before = md5(css)

OLD = "  --sb-green: #244317;"
NEW = ("  /* The V10 product page's green, read off the live page: its promo bar, its\n"
       "     add-to-bag button and its pair numbers all compute to #095946. The bag was\n"
       "     still carrying #244317, the older theme green, so the two surfaces did not\n"
       "     agree across the hand-off from product page to cart. */\n"
       "  --sb-green: #095946;")
assert css.count(OLD) == 1, "green token not unique: %d" % css.count(OLD)
css = css.replace(OLD, NEW)

OLD_H = ".sb-cart__go:hover { background: #1C3512; }"
NEW_H = ("/* The darker press state keeps the relationship the bag already had: #244317 ->\n"
         "   #1C3512 is a x0.78 darkening, so #095946 darkens the same way. Derived, not\n"
         "   eyeballed, so the hover sits the same distance from the base as before. */\n"
         ".sb-cart__go:hover { background: #074637; }")
assert css.count(OLD_H) == 1, "hover not unique"
css = css.replace(OLD_H, NEW_H)

# The comments above quote the old hex codes on purpose, to record where the new ones
# came from. So the check strips comments first and asserts no old green survives in an
# actual DECLARATION - which is the thing that would still paint.
code = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
leftover = [h for h in ("#244317", "#1C3512") if h in code]
assert not leftover, "an old green survived in live CSS: %s" % leftover
print("\n  sb-cart.css  %s -> %s" % (before, md5(css)))

again = gql(READ, {"id": GID, "names": [NAME]})["theme"]
if md5((again["files"]["nodes"][0].get("body") or {}).get("content") or "") != before:
    raise SystemExit("REFUSED: sb-cart.css changed since it was read")

res = gql(UPSERT, {"id": GID,
                   "files": [{"filename": NAME, "body": {"type": "TEXT", "value": css}}]})
if res["themeFilesUpsert"]["userErrors"]:
    raise SystemExit("REFUSED: %s" % json.dumps(res["themeFilesUpsert"]["userErrors"]))
print("  wrote %s" % NAME)

for attempt in range(6):
    time.sleep(4)
    b = gql(READ, {"id": GID, "names": [NAME]})["theme"]
    got = (b["files"]["nodes"][0].get("body") or {}).get("content") or ""
    if md5(got) == md5(css):
        print("  read-back after %ds: MATCHES" % ((attempt + 1) * 4))
        with open("live-cart/assets__sb-cart.css", "w", encoding="utf-8",
                  newline="\n") as f:
            f.write(got)
        sys.exit(0)
sys.exit("read-back never converged")
