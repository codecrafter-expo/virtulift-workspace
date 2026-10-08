"""Reviews: lead with photo reviews so customer images are visible immediately
(especially on mobile, where only ~4 cards show before "Load more").

The section already supports a "Reviews with Images" sort (images first, then
rating). This makes it the DEFAULT selected option instead of "Highest to
Lowest Rating", so the first cards a visitor sees carry photos. An explicit
?cr_sort=... in the URL still wins, and the shopper can re-sort freely.
"""
import json
import sys
import urllib.parse
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

KEY = "sections/celeste-product-reviews.liquid"
MIRROR = "sections__celeste-product-reviews.liquid"
RUN_ROOT = hc.OUTPUT.parent
MARKER = '<option value="images" selected>'

EDITS = [
    # make "Reviews with Images" the selected default in the markup
    ('<option value="rating_desc">Highest to Lowest Rating</option>',
     '<option value="rating_desc">Highest to Lowest Rating</option>'),  # unchanged anchor guard
    ('<option value="images">Reviews with Images</option>',
     '<option value="images" selected>Reviews with Images</option>'),
    # JS fallback default when the select is absent
    ("const mode = sortSelect ? sortSelect.value : 'rating_desc';",
     "const mode = sortSelect ? sortSelect.value : 'images';"),
    # keep the URL clean: omit the param when it equals the new default
    ("if (state.sort && state.sort !== 'rating_desc') params.set('cr_sort', state.sort);",
     "if (state.sort && state.sort !== 'images') params.set('cr_sort', state.sort);"),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    theme = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", theme["name"], theme["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(KEY)),
                token)["asset"]["value"]
    print("fetched (%d bytes)" % len(live))
    if MARKER in live:
        raise SystemExit("ABORT: already patched.")
    (RUN_ROOT / "theme_live" / "_orig" / MIRROR.replace(".liquid", ".PRE_PHOTOSFIRST.liquid")
     ).write_text(live, encoding="utf-8")
    patched = live
    for i, (old, new) in enumerate(EDITS):
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT %d: %d matches for %.70r" % (i, n, old))
        patched = patched.replace(old, new)
    print("applied %d edits (%+d bytes)" % (len(EDITS), len(patched) - len(live)))
    if dry:
        print("[dry-run]")
        return
    _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
         {"asset": {"key": KEY, "value": patched}})
    (RUN_ROOT / "theme_live" / MIRROR).write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced")


if __name__ == "__main__":
    main(sys.argv[1:])
