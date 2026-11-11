# -*- coding: utf-8 -*-
"""Two defects the owner saw in the bag, fixed at their source.

 1. The line name carried the offer: "UltraSculpt Leggings - Buy 2, Get 2 FREE", so a
    row said the same thing three times - title, badge, sentence. clx-v10-cart.js wrote
    it in; the suffix comes off there, and sb-cart.js also strips it when rendering so
    bags that ALREADY hold the old name clean themselves up without the shopper
    re-adding anything.

 2. The badge and "Remove bundle" stacked instead of sharing a line. .sb-line__meta is
    flex-wrap:wrap, and the red pill is wider than the muted sentence the paid rows get
    (uppercase, letter-spaced, padded), so the free rows tipped over the available width
    and wrapped. Fixed with a --v10 modifier rather than by changing .sb-line__meta,
    which dresses the V3 bag that is live and signed off.

Every write is guarded: the file must still be byte-for-byte what the edit was built
from, and is read back after.
"""
import hashlib, io, json, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

THEME = "146022301747"
GID = "gid://shopify/OnlineStoreTheme/" + THEME
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:10){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""


def md5(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def fetch(names):
    d = gql(READ, {"id": GID, "names": names})["theme"]
    return {n["filename"]: (n.get("body") or {}).get("content") or ""
            for n in d["files"]["nodes"]}

NAMES = ["assets/clx-v10-cart.js", "assets/sb-cart.js", "assets/sb-cart.css"]
cur = fetch(NAMES)
before = {k: md5(v) for k, v in cur.items()}

# ---------------------------------------------------------------- 1. the line name
v10 = cur["assets/clx-v10-cart.js"]
OLD_NAME = ("_sb_name: 'UltraSculpt Leggings - Buy ' + n + ', Get ' + n + ' FREE'")
NEW_NAME = ("_sb_name: 'UltraSculpt Leggings'")
assert v10.count(OLD_NAME) == 1, "name anchor not unique: %d" % v10.count(OLD_NAME)
v10 = v10.replace(OLD_NAME, NEW_NAME)

# ------------------------------------------------- 2. strip the suffix when rendering
js = cur["assets/sb-cart.js"]
OLD_RD = "      name: prop(item, '_sb_name') || item.product_title,"
NEW_RD = (
    "      /* The offer used to be welded onto the line name, so a row read\n"
    "         \"UltraSculpt Leggings - Buy 2, Get 2 FREE\" above a badge saying the same\n"
    "         thing again. New adds carry the clean name; this takes the suffix off the\n"
    "         bags that already hold the old one, so nobody has to empty their bag. */\n"
    "      name: (prop(item, '_sb_name') || item.product_title || '')\n"
    "        .replace(/\s*[-\u2013\u2014]\s*Buy\s*\d+\s*,\s*Get\s*\d+\s*FREE\s*$/i, ''),")
assert js.count(OLD_RD) == 1, "render-name anchor not unique"
js = js.replace(OLD_RD, NEW_RD)

# -------------------------------------------- 3. mark the V10 meta row for the CSS
OLD_META = ("      under = '<div class=\"sb-line__meta\">' +\n"
            "        (r.free\n")
NEW_META = ("      under = '<div class=\"sb-line__meta sb-line__meta--v10\">' +\n"
            "        (r.free\n")
assert js.count(OLD_META) == 1, "v10 meta anchor not unique: %d" % js.count(OLD_META)
js = js.replace(OLD_META, NEW_META)

# ------------------------------------------------------- 4. keep them on one line
css = cur["assets/sb-cart.css"]
ADD = """

/* ---- V10 bundle rows: the badge and "Remove bundle" share one line ----
   .sb-line__meta is flex-wrap:wrap. The paid rows get a muted sentence ("Buy 2, Get 2
   FREE", 13px, no padding) and it fits beside the remove control; the free rows get the
   red pill instead, which is uppercase, letter-spaced and padded, so the pair measured
   wider than the row and wrapped - the badge on one line, "Remove bundle" under it.
   Scoped to a --v10 modifier on purpose: .sb-line__meta also dresses the V3 bag, which
   is live and signed off, and nothing there should move. nowrap keeps them together;
   the pill may shrink its type a little on a narrow phone rather than push the control
   onto its own line, and neither one breaks mid-word. */
.sb-line__meta--v10{flex-wrap:nowrap;align-items:center;gap:8px}
.sb-line__meta--v10 .sb-line__tag{margin-top:0;flex:0 1 auto;white-space:nowrap;
  font-size:clamp(8.5px,2.45vw,10.5px);padding:3px 6px}
.sb-line__meta--v10 .sb-line__pair{flex:0 1 auto;white-space:nowrap}
.sb-line__meta--v10 .sb-line__rm{margin-top:0;flex:0 0 auto;white-space:nowrap;
  font-size:12.5px}
"""
assert "sb-line__meta--v10" not in css, "already patched"
css = css + ADD

new = {"assets/clx-v10-cart.js": v10, "assets/sb-cart.js": js, "assets/sb-cart.css": css}

print("                            on live now                        installing")
for k in NAMES:
    print("  %-24s %s  ->  %s" % (os.path.basename(k), before[k], md5(new[k])))

# re-read immediately before writing: refuse if anything moved under us
again = fetch(NAMES)
for k in NAMES:
    if md5(again[k]) != before[k]:
        raise SystemExit("REFUSED: %s changed since it was read" % k)

res = gql(UPSERT, {"id": GID, "files": [
    {"filename": k, "body": {"type": "TEXT", "value": v}} for k, v in new.items()]})
errs = res["themeFilesUpsert"]["userErrors"]
if errs:
    raise SystemExit("REFUSED by Shopify: %s" % json.dumps(errs))
print("\nwrote: %s" % ", ".join(
    f["filename"] for f in res["themeFilesUpsert"]["upsertedThemeFiles"]))

back = fetch(NAMES)
ok = True
for k in NAMES:
    good = md5(back[k]) == md5(new[k])
    ok = ok and good
    print("  read-back %-24s %s  %s" % (os.path.basename(k), md5(back[k]),
                                        "MATCHES" if good else "DIFFERS"))
print("\n%s" % ("all three files verified on the live theme" if ok else "MISMATCH"))
for k in NAMES:
    with open(os.path.join("live-cart", os.path.basename(k)), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(back[k])
sys.exit(0 if ok else 1)
