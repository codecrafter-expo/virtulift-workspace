"""Upsert the V5 "Buy 2, Get 2 Free" files onto an UNPUBLISHED theme.

    python push.py <theme_id>            # dry run, says what would change
    python push.py <theme_id> --write

Every filename here is NEW - nothing on the host theme is overwritten, which is why this
can be staged on a shared dev theme without disturbing whatever is already being reviewed
there. The script refuses to write if a target filename already exists with different
content unless --force is given, so a second run cannot silently clobber someone's edit.

Refuses the published theme on the role the API reports, not on a hard-coded id - the id
in celeste-pdp-rebuild/tools/shopify_api.py is stale and a stale allowlist is how you
write to live by accident.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))

# theme filename -> local path under dist/. Anything not listed cannot be pushed.
FILES = {
    "sections/clx-square-pdp-v5.liquid": "dist/sections/clx-square-pdp-v5.liquid",
    "snippets/clx-pdp-quad-script.liquid": "dist/snippets/clx-pdp-quad-script.liquid",
    "snippets/clx-pdp-variant-script-v5.liquid": "dist/snippets/clx-pdp-variant-script-v5.liquid",
    "snippets/clx-pdp-shoplook-script-v5.liquid": "dist/snippets/clx-pdp-shoplook-script-v5.liquid",
    "templates/product.square-hero-v5.json": "dist/templates/product.square-hero-v5.json",
    "templates/product.square-hero-v5-b1g1f.json":
        "dist/templates/product.square-hero-v5-b1g1f.json",
}

# handle -> theme filename, for the preview links printed after a write
PREVIEWS = [
    ("ultrasculpt-high-waisted-tummy-control-leggings-v5-0", "Buy 2 Get 2 Free"),
    ("ultrasculpt-high-waisted-tummy-control-leggings-v5-0-bogo", "Buy 1 Get 1 Free"),
]

Q_THEME = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
  files(filenames:$n, first:25){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""

M_UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename }
    userErrors{ filename message code } } }"""


def norm(s):
    return (s or "").replace("\r\n", "\n")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme = sys.argv[1]
    write = "--write" in sys.argv
    force = "--force" in sys.argv
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme

    local = {}
    for fn, rel in FILES.items():
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.exists(p):
            raise SystemExit("missing local file (run build.py first): " + p)
        local[fn] = open(p, encoding="utf-8").read()

    t = gql(Q_THEME, {"id": gid, "n": sorted(FILES)})["theme"]
    print("theme %s  role=%s  name=%r" % (theme, t["role"], t["name"]))
    if t["role"] == "MAIN":
        raise SystemExit("REFUSED: that is the published theme. V5 stages on an "
                         "unpublished theme and goes live only when the owner says so.")

    have = {}
    for n in t["files"]["nodes"]:
        have[n["filename"]] = (n.get("body") or {}).get("content")

    todo, clash = [], []
    for fn in sorted(FILES):
        cur = have.get(fn)
        if cur is None:
            print("  NEW      %s  (%d bytes)" % (fn, len(local[fn])))
            todo.append(fn)
        elif norm(cur) == norm(local[fn]):
            print("  current  %s" % fn)
        else:
            print("  DIFFERS  %s  (local %d bytes, theme %d bytes)"
                  % (fn, len(local[fn]), len(cur)))
            clash.append(fn)
            todo.append(fn)

    if clash and not force:
        raise SystemExit("\nREFUSED: %d file(s) already exist on that theme with other "
                         "content:\n  %s\nRe-run with --force only if you know that is "
                         "your own earlier push." % (len(clash), "\n  ".join(clash)))

    if not todo:
        print("nothing to do")
        return
    if not write:
        print("\nDRY RUN - re-run with --write to push %d file(s)" % len(todo))
        return

    files = [{"filename": fn, "body": {"type": "TEXT", "value": local[fn]}} for fn in todo]
    res = gql(M_UPSERT, {"id": gid, "files": files})["themeFilesUpsert"]
    errs = res.get("userErrors") or []
    for f in res.get("upsertedThemeFiles") or []:
        print("  wrote    %s" % f["filename"])
    for e in errs:
        print("  ERROR    %s: %s (%s)" % (e.get("filename"), e.get("message"), e.get("code")))
    if errs:
        raise SystemExit(1)
    print()
    for handle, label in PREVIEWS:
        print("%-18s https://celestelamour.com/products/%s?preview_theme_id=%s"
              % (label, handle, theme))


if __name__ == "__main__":
    main()
