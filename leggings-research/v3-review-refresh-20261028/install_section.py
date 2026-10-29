# -*- coding: utf-8 -*-
"""Install draft/sections/celeste-product-reviews.liquid onto a theme.

    python install_section.py --theme 146796412979 --write        # a draft
    python install_section.py --theme 146022301747 --write --live # the storefront

Writing to the PUBLISHED theme needs --live as well as --write, so it cannot happen by
habit or by a mistyped id. The owner asked for the live write on 2026-10-29; the draft
remains for previewing later work.
"""
import argparse, hashlib, io, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

HERE = os.path.dirname(os.path.abspath(__file__))
F = "sections/celeste-product-reviews.liquid"
SRC = os.path.join(HERE, "draft", "sections", "celeste-product-reviews.liquid")
BACK = os.path.join(HERE, "rollback", "sections", "celeste-product-reviews.liquid")

ONE = "query($id:ID!){ theme(id:$id){ id name role } }"
READ = ("query($id:ID!,$n:[String!]){ theme(id:$id){ files(first:5, filenames:$n){"
        " nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }")
UPSERT = ("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){"
          " themeFilesUpsert(themeId:$id, files:$files){ upsertedThemeFiles{ filename }"
          " userErrors{ code field filename message } } }")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args()

    gid = "gid://shopify/OnlineStoreTheme/" + a.theme
    t = gql(ONE, {"id": gid})["theme"]
    print("target: %s  %r  role=%s" % (a.theme, t["name"], t["role"]))
    if t["role"] == "MAIN" and not a.live:
        raise SystemExit("REFUSED: that is the PUBLISHED theme. Pass --live as well.")

    want = io.open(SRC, encoding="utf-8", newline="").read()
    have = gql(READ, {"id": gid, "n": [F]})["theme"]["files"]["nodes"][0]["body"]["content"]
    print("  on the theme : %7d chars  md5 %s"
          % (len(have), hashlib.md5(have.encode()).hexdigest()))
    print("  to install   : %7d chars  md5 %s"
          % (len(want), hashlib.md5(want.encode()).hexdigest()))
    if have == want:
        print("\nalready installed - nothing to do.")
        return 0

    # THE ROLLBACK IS THE PRISTINE SECTION AND MUST NOT MOVE. An earlier version of
    # this script refreshed it from whatever was on the theme, which on the second live
    # push overwrote the untouched original with the already-patched file - the one
    # thing a rollback exists not to be. It is now only ever verified, never written.
    PRISTINE = "fd571bc5b71987e5b82c4f7083893466"
    saved = io.open(BACK, encoding="utf-8", newline="").read()
    got = hashlib.md5(saved.encode()).hexdigest()
    if got != PRISTINE:
        raise SystemExit("REFUSED: rollback/ is %s, not the pristine %s. Restore it "
                         "from before/ before writing anything." % (got, PRISTINE))
    print("  rollback verified pristine (%s)" % PRISTINE[:12])

    if not a.write:
        print("\nDRY RUN. nothing written. re-run with --write")
        return 0

    r = gql(UPSERT, {"id": gid, "files": [{"filename": F,
                                           "body": {"type": "TEXT", "value": want}}]})
    r = r["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("themeFilesUpsert: %s" % r["userErrors"])
    print("\nwrote %s" % r["upsertedThemeFiles"])
    back = gql(READ, {"id": gid, "n": [F]})["theme"]["files"]["nodes"][0]["body"]["content"]
    ok = back == want
    print("read-back: %s" % ("MATCHES" if ok else "DIFFERS (API reads can be cached)"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
