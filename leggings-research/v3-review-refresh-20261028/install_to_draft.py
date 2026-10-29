# -*- coding: utf-8 -*-
"""Install the prepared review section into the DRAFT theme, and nothing else.

    python install_to_draft.py            # plan only, writes nothing
    python install_to_draft.py --write

Refuses any target whose role is not UNPUBLISHED, so it cannot touch the storefront
however it is called. One file is written: sections/celeste-product-reviews.liquid.
"""
import argparse, hashlib, io, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

DRAFT = "146796412979"
F = "sections/celeste-product-reviews.liquid"
SRC = "draft/sections/celeste-product-reviews.liquid"

ONE = """query($id:ID!){ theme(id:$id){ id name role } }"""
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ role
  files(first:5, filenames:$n){ nodes{ filename checksumMd5
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename }
    userErrors{ code field filename message } } }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    gid = "gid://shopify/OnlineStoreTheme/" + DRAFT
    t = gql(ONE, {"id": gid})["theme"]
    print("target: %s  %r  role=%s" % (DRAFT, t["name"], t["role"]))
    if t["role"] != "UNPUBLISHED":
        raise SystemExit("REFUSED: role is %s, not UNPUBLISHED" % t["role"])

    want = io.open(SRC, encoding="utf-8", newline="").read()
    cur = gql(READ, {"id": gid, "n": [F]})["theme"]["files"]["nodes"]
    if not cur:
        raise SystemExit("REFUSED: %s is not on the draft theme" % F)
    have = cur[0]["body"]["content"]

    print("\n%s" % F)
    print("  on the draft now : %d chars  md5 %s"
          % (len(have), hashlib.md5(have.encode()).hexdigest()))
    print("  to install       : %d chars  md5 %s"
          % (len(want), hashlib.md5(want.encode()).hexdigest()))
    if have == want:
        print("\nalready installed - nothing to do.")
        return 0

    # the draft is a fresh duplicate, so what is on it should be the live text
    rb = io.open("rollback/sections/celeste-product-reviews.liquid",
                 encoding="utf-8", newline="").read()
    print("  matches the saved rollback (i.e. the live text): %s" % (have == rb))
    if have != rb:
        raise SystemExit("REFUSED: the draft's copy is not the live text this patch "
                         "was rebased onto - re-read and rebase before installing")

    if not a.write:
        print("\nDRY RUN. nothing written. re-run with --write")
        return 0

    r = gql(UPSERT, {"id": gid,
                     "files": [{"filename": F,
                                "body": {"type": "TEXT", "value": want}}]})
    r = r["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("themeFilesUpsert: %s" % r["userErrors"])
    print("\nwrote %s" % r["upsertedThemeFiles"])

    back = gql(READ, {"id": gid, "n": [F]})["theme"]["files"]["nodes"][0]
    got = back["body"]["content"]
    ok = got == want
    print("read-back md5 : %s   %s"
          % (hashlib.md5(got.encode()).hexdigest(),
             "MATCHES" if ok else "DOES NOT MATCH (the API read may be cached; re-check)"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
