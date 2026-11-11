# -*- coding: utf-8 -*-
"""The V10 promo bar floats over the desktop page. Put it back in the flow.

.clx-annc is position:fixed at EVERY width (snippets/clx-square-pdp-styles.liquid), with
.clx-sqp{padding-top:var(--clx-annc)} making room for it. On a phone that is the intended
pattern and the owner signed it off.

From 1024 up the theme header changes shape: the green ticker moves to top:0 (0-40) and
the header sits at 40-154. measureHeader therefore reports --clx-hdr = 154, and the bar is
pinned there - a full-VIEWPORT-width green band hanging over the gallery and the info
column for the whole scroll, and jumping to 94 when the header collapses by 60px.

Fixed at 1024, which is the header's own desktop breakpoint AND what clx-v10-gallery.js
already calls `desktop`. Below it the page uses the phone layout, which is signed off.

Scoped through clx-v10-palette.liquid, whose selectors pin every rule to this section id,
so the V3/V2/square-hero PDPs that share .clx-annc cannot be reached.

The gallery is corrected with it: measure() reserved --clx-hdr + --clx-annc for a bar that
was floating there. Now it asks whether the bar is actually fixed instead of assuming it,
so the sticky column does not sit 44px low - and it stays right if the breakpoint moves.
"""
import hashlib, json, os, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

GID = "gid://shopify/OnlineStoreTheme/146022301747"
READ = """query($id:ID!,$names:[String!]){ theme(id:$id){
  files(filenames:$names, first:10){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ field message } } }"""
md5 = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()
NAMES = ["snippets/clx-v10-palette.liquid", "assets/clx-v10-gallery.js"]


def fetch():
    d = gql(READ, {"id": GID, "names": NAMES})["theme"]
    return {n["filename"]: (n.get("body") or {}).get("content") or ""
            for n in d["files"]["nodes"]}


cur = fetch()
before = {k: md5(v) for k, v in cur.items()}
pal, gal = cur["snippets/clx-v10-palette.liquid"], cur["assets/clx-v10-gallery.js"]

assert "min-width:1024px" not in pal, "palette already carries a 1024 block"
assert pal.rstrip().endswith("</style>"), "palette does not end in </style>"

SEL = "body #MainContent #shopify-section-{{ section.id }}.clx-v10.clx-sqp"
BLOCK = """
/* ---- desktop: the promo bar belongs in the flow, not fixed over the page ----
   .clx-annc is position:fixed at every width, with .clx-sqp{padding-top:var(--clx-annc)}
   making room for it. On a phone that is the intended pattern and it is signed off. From
   1024 up the theme header changes shape - the green ticker moves to top:0 and the header
   runs 40 to 154 - so --clx-hdr becomes 154 and the bar is pinned there: a full-viewport
   green band hanging over the gallery and the info column for the whole scroll, jumping to
   94 when the header collapses by 60. In the flow it reads as what it is, one line across
   the top of the section, and it scrolls away with the page.
   1024 is the header's own desktop breakpoint and what clx-v10-gallery.js calls desktop;
   below it the page uses the phone layout. Scoped to this section id, so the V3 PDPs that
   share .clx-annc are untouched. */
@media (min-width:1024px){
__SEL__ .clx-annc{position:static!important;top:auto!important;z-index:auto!important}
__SEL__{padding-top:0!important}
}
</style>""".replace("__SEL__", SEL)

pal = pal.rstrip()
pal = pal[:pal.rfind("</style>")].rstrip("\n") + "\n" + BLOCK + "\n"

OLD_J = ("   const header=(parseFloat(css.getPropertyValue('--clx-hdr'))||0)"
         "+(parseFloat(css.getPropertyValue('--clx-annc'))||0)+12;")
NEW_J = ("   // The bar only costs the page its height while it is FIXED. From 1024 up it\n"
         "   // sits in the flow and scrolls away, so reserving --clx-annc as well would\n"
         "   // start the sticky column ~44px low. Asked, not assumed, so this stays right\n"
         "   // if the breakpoint ever moves.\n"
         "   const bar=document.querySelector('.clx-annc');\n"
         "   const barFixed=!!bar&&getComputedStyle(bar).position==='fixed';\n"
         "   const header=(parseFloat(css.getPropertyValue('--clx-hdr'))||0)"
         "+(barFixed?(parseFloat(css.getPropertyValue('--clx-annc'))||0):0)+12;")
assert gal.count(OLD_J) == 1, "gallery header line not unique: %d" % gal.count(OLD_J)
gal = gal.replace(OLD_J, NEW_J)

new = {"snippets/clx-v10-palette.liquid": pal, "assets/clx-v10-gallery.js": gal}
for k in NAMES:
    print("  %-30s %s -> %s" % (os.path.basename(k), before[k], md5(new[k])))

again = fetch()
for k in NAMES:
    if md5(again[k]) != before[k]:
        raise SystemExit("REFUSED: %s changed since it was read" % k)

res = gql(UPSERT, {"id": GID, "files": [
    {"filename": k, "body": {"type": "TEXT", "value": v}} for k, v in new.items()]})
if res["themeFilesUpsert"]["userErrors"]:
    raise SystemExit("REFUSED: %s" % json.dumps(res["themeFilesUpsert"]["userErrors"]))
print("\nwrote: %s" % ", ".join(f["filename"]
                                for f in res["themeFilesUpsert"]["upsertedThemeFiles"]))

for attempt in range(6):
    time.sleep(4)
    back = fetch()
    if all(md5(back[k]) == md5(new[k]) for k in NAMES):
        print("read-back after %ds: BOTH MATCH" % ((attempt + 1) * 4))
        os.makedirs("live-v10", exist_ok=True)
        for k in NAMES:
            with open(os.path.join("live-v10", os.path.basename(k)), "w",
                      encoding="utf-8", newline="\n") as f:
                f.write(back[k])
        sys.exit(0)
sys.exit("read-back never converged")
