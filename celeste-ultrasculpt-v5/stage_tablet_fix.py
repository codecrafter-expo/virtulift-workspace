"""Stage the iPad PDP fix on an unpublished theme, faithful to MAIN.

    python stage_tablet_fix.py            # show what would change
    python stage_tablet_fix.py --write    # push it

The staging themes carry OLDER copies of the PDP files than MAIN (styles 49,069 vs
55,258; section 331,103 vs 334,214), so a preview built on what is already there would
not show what MAIN would actually do. This copies MAIN's current section, styles snippet
and V3 template across, with the tablet fix applied to the styles snippet in place.

It refuses any theme whose role is not UNPUBLISHED, read from the API at run time rather
than trusted from a constant.

The fix itself is one media query, `(min-width:768px) and (max-width:1023px)`:
  - the info panel's children were capped at 680px while the media ran the full width,
    so at 820 every line of copy stopped 110px short of the image's right edge;
  - the gallery item is square, so the first photo was 736px tall at 768 and 788px at
    820 and the entire first screen was photograph.
Phone (<768) and desktop (>=1024) rules are not touched.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

MAIN = "146022301747"
STAGING = "146566709299"
FILES = ["sections/clx-square-pdp.liquid",
         "snippets/clx-square-pdp-styles.liquid",
         "templates/product.square-hero-v3.json"]

OLD = """  /* one readable measure rather than a 990px line of body copy */
  .shopdev.clx-sqp .pdp-info-panel > *{max-width:680px}
  .shopdev.clx-sqp .clx-sq-hero{max-width:680px}
}"""

NEW = """  /* 2026-10-28: both were max-width:680px. The panel is already 100% here, so the
     copy stopped 110px short of the image's right edge at 820 - a broken column
     rather than a readable measure. Let the children use the width that is there. */
  .shopdev.clx-sqp .pdp-info-panel > *{max-width:none}
  .shopdev.clx-sqp .clx-sq-hero{max-width:none}

  /* The gallery item is square, so the first photo came out 736px tall at 768 and
     788px at 820: the whole first screen was photograph and neither the colour
     picker nor the price was reachable. Clamp it against the viewport instead of
     the column, and crop rather than squash. */
  .shopdev.clx-sqp .pdp-media-panel .pdp-media-item,
  .shopdev.clx-sqp .pdp-media-panel .pdp-media-item img{max-height:58vh}
  .shopdev.clx-sqp .pdp-media-panel .pdp-media-item img{height:58vh;object-fit:cover}

  /* The theme's own brand / title / price / rating blocks are hidden on the phone
     (a rule that stops at 768) and hidden again from 1024 up, so 769-1023 was a gap
     where nobody hid them: under the bullets the page repeated
     "Celeste L'Amour UltraSculpt / UltraSculpt High-Waisted Tummy Control Leggings
     V3.0 / 4.6 (10,837)", duplicating the clx-sq hero block above it. Same long-form
     selectors as the >=1024 rule - the theme serves the price and rating row from a
     (1,3,1) selector that a plain (0,3,0) loses to even with !important.
     .pdp-product-brand is the class the brand line actually carries here. */
  body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-info-panel .pdp-block-brand,
  body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-info-panel .pdp-product-brand,
  body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-info-panel .pdp-block-title-wrap,
  body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-info-panel .pdp-block-price,
  body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-info-panel .pdp-rating-promo-row,
  .shopdev.clx-sqp .pdp-info-panel .pdp-block-brand,
  .shopdev.clx-sqp .pdp-info-panel .pdp-product-brand,
  .shopdev.clx-sqp .pdp-info-panel .pdp-block-title-wrap,
  .shopdev.clx-sqp .pdp-info-panel .pdp-block-price,
  .shopdev.clx-sqp .pdp-info-panel .pdp-rating-promo-row{display:none !important}
}"""

Q = """query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    name role
    files(filenames: $names, first: 10) {
      nodes { filename size body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}"""

M = """mutation($id: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $id, files: $files) {
    upsertedThemeFiles { filename }
    userErrors { filename message }
  }
}"""


def fetch(theme_id):
    t = gql(Q, {"id": "gid://shopify/OnlineStoreTheme/" + theme_id,
                "names": FILES})["theme"]
    return t, {n["filename"]: n["body"]["content"] for n in t["files"]["nodes"]}


def main():
    write = "--write" in sys.argv

    main_t, main_files = fetch(MAIN)
    stage_t, stage_files = fetch(STAGING)
    print("source : %-12s %-11s %s" % (MAIN, main_t["role"], main_t["name"][:40]))
    print("target : %-12s %-11s %s" % (STAGING, stage_t["role"], stage_t["name"][:40]))

    if stage_t["role"] != "UNPUBLISHED":
        raise SystemExit("REFUSED: target role is %s, not UNPUBLISHED. This script only "
                         "ever writes to an unpublished theme." % stage_t["role"])
    if main_t["role"] != "MAIN":
        raise SystemExit("REFUSED: %s is not MAIN any more - check the ids." % MAIN)

    css = main_files["snippets/clx-square-pdp-styles.liquid"]
    if css.count(OLD) != 1:
        raise SystemExit("REFUSED: the 768-1023 block on MAIN is not what this patch "
                         "expects (found %d matches). It has been edited since; re-read "
                         "it before changing anything." % css.count(OLD))
    patched = css.replace(OLD, NEW, 1)
    print("\nstyles snippet: %d -> %d bytes (+%d)"
          % (len(css.encode()), len(patched.encode()),
             len(patched.encode()) - len(css.encode())))

    payload = []
    for fn in FILES:
        body = patched if fn.endswith("clx-square-pdp-styles.liquid") else main_files[fn]
        cur = stage_files.get(fn, "")
        print("  %-46s staging %7d -> %7d %s"
              % (fn, len(cur.encode()), len(body.encode()),
                 "(same)" if cur == body else "(REPLACED)"))
        payload.append({"filename": fn,
                        "body": {"type": "TEXT", "value": body}})

    print("\nNote: the V5 pages staged on this theme also render "
          "clx-square-pdp-styles.liquid, so they pick up the same tablet rules.")

    if not write:
        print("\nNOTHING WAS WRITTEN. Re-run with --write to stage it.")
        return

    r = gql(M, {"id": "gid://shopify/OnlineStoreTheme/" + STAGING,
                "files": payload})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("failed: %s" % r["userErrors"])
    for f in r["upsertedThemeFiles"]:
        print("  staged %s" % f["filename"])
    print("\npreview:")
    print("  https://celestelamour.com/products/"
          "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
          "?preview_theme_id=%s" % STAGING)


if __name__ == "__main__":
    main()
