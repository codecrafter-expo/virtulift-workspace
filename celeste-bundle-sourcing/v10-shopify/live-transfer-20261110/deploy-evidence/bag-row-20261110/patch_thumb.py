# -*- coding: utf-8 -*-
"""The cart thumbnails letterbox: a square photo in a 76x92 box.

The cart images are 1254x1254 - square. The box is 76x92 (ratio .826) with
object-fit:contain over background var(--sb-card) #F3F1EC, so the photo renders 76x76 and
8px of beige shows above and below it.

Recolouring that strip would not fix it: the photo's own background is rgb(218,223,228),
a COOL grey-blue, while the card beige is warm. Any colour put behind a contained image
is a second off-white meeting the first, which is what reads as a grey layer. So the
letterbox is removed instead of restyled - the box is squared to the asset, and
object-fit:cover guarantees a fill for anything in the bag that is not square (the upsell
tank, the belt bag) rather than trading a beige band for a white one.

Squaring is free for these photos: at a matching aspect, cover crops nothing.

The attributes on the <img> are squared too, so the row reserves the right space before
the CSS lands and nothing jumps.

Shared with the V3 bag by design - the same letterboxing is there, and the same media.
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
NAMES = ["assets/sb-cart.css", "assets/sb-cart.js"]


def fetch():
    d = gql(READ, {"id": GID, "names": NAMES})["theme"]
    return {n["filename"]: (n.get("body") or {}).get("content") or ""
            for n in d["files"]["nodes"]}


cur = fetch()
before = {k: md5(v) for k, v in cur.items()}
css, js = cur["assets/sb-cart.css"], cur["assets/sb-cart.js"]

OLD = """.sb-line__img {
  width: 76px; height: 92px; flex: none; object-fit: contain;
  background: var(--sb-card); border-radius: 6px;
}"""
NEW = """/* Square, because the photographs are square (1254x1254). The box used to be 76x92
   with object-fit:contain, which rendered the photo 76x76 and left 8px of card beige
   above and below it. That strip could not be fixed by recolouring: the photographs sit
   on rgb(218,223,228), a cool grey, and the card is a warm beige, so any fill behind a
   contained image is a second off-white meeting the first. cover keeps anything in the
   bag that is NOT square (the upsell tank, the belt bag) filling the box instead of
   trading one band for another; at a matching aspect it crops nothing. */
.sb-line__img {
  width: 76px; height: 76px; flex: none; object-fit: cover;
  background: var(--sb-card); border-radius: 6px;
}"""
assert css.count(OLD) == 1, "base thumb rule not unique: %d" % css.count(OLD)
css = css.replace(OLD, NEW)

for old, new in ((".sb-line__img { width: 64px; height: 78px; }",
                  ".sb-line__img { width: 64px; height: 64px; }"),
                 (".sb-line__img { width: 56px; height: 68px; }",
                  ".sb-line__img { width: 56px; height: 56px; }")):
    assert css.count(old) == 1, "breakpoint rule not unique: %r" % old
    css = css.replace(old, new)

OLD_ATTR = 'alt="" loading="lazy" width="76" height="92">'
NEW_ATTR = 'alt="" loading="lazy" width="76" height="76">'
assert js.count(OLD_ATTR) == 1, "img attrs not unique"
js = js.replace(OLD_ATTR, NEW_ATTR)

new = {"assets/sb-cart.css": css, "assets/sb-cart.js": js}
for k in NAMES:
    print("  %-20s %s -> %s" % (os.path.basename(k), before[k], md5(new[k])))

again = fetch()
for k in NAMES:
    if md5(again[k]) != before[k]:
        raise SystemExit("REFUSED: %s changed since it was read" % k)

res = gql(UPSERT, {"id": GID, "files": [
    {"filename": k, "body": {"type": "TEXT", "value": v}} for k, v in new.items()]})
if res["themeFilesUpsert"]["userErrors"]:
    raise SystemExit("REFUSED by Shopify: %s"
                     % json.dumps(res["themeFilesUpsert"]["userErrors"]))
print("\nwrote: %s" % ", ".join(f["filename"]
                                for f in res["themeFilesUpsert"]["upsertedThemeFiles"]))

# a read immediately after an upsert can still serve the old body - retry, don't conclude
for attempt in range(6):
    time.sleep(4)
    back = fetch()
    if all(md5(back[k]) == md5(new[k]) for k in NAMES):
        print("read-back after %ds: BOTH MATCH" % ((attempt + 1) * 4))
        for k in NAMES:
            with open(os.path.join("live-cart", os.path.basename(k)), "w",
                      encoding="utf-8", newline="\n") as f:
                f.write(back[k])
        sys.exit(0)
sys.exit("read-back never converged")
