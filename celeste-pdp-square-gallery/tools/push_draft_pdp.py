# -*- coding: utf-8 -*-
"""Push the PDP section + its snippets to an UNPUBLISHED theme.

    python tools/push_draft_pdp.py --theme 146796412979
    python tools/push_draft_pdp.py --theme 146796412979 --write

For previewing work the owner has not approved for the storefront. It refuses any target
whose role is not UNPUBLISHED, so it cannot reach the live theme however it is called -
that is what tools/push_live_pdp.py is for, deliberately separate.

Only the three files this project owns outright are sent. The templates and the layout
on a fresh duplicate already match MAIN, and nothing here needs them changed.
"""
import argparse, hashlib, io, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(HERE, "build")
FILES = ["sections/clx-square-pdp.liquid",
         "snippets/clx-square-pdp-styles.liquid",
         "snippets/clx-strip-hint.liquid"]

ONE = "query($id:ID!){ theme(id:$id){ id name role } }"
READ = ("query($id:ID!,$n:[String!]){ theme(id:$id){ files(first:20, filenames:$n){"
        " nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }")
UPSERT = ("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){"
          " themeFilesUpsert(themeId:$id, files:$files){ upsertedThemeFiles{ filename }"
          " userErrors{ code field filename message } } }")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    gid = "gid://shopify/OnlineStoreTheme/" + a.theme
    t = gql(ONE, {"id": gid})["theme"]
    print("target: %s  %r  role=%s" % (a.theme, t["name"], t["role"]))
    if t["role"] != "UNPUBLISHED":
        raise SystemExit("REFUSED: role is %s. This script only writes to a draft."
                         % t["role"])

    have = {n["filename"]: n["body"]["content"]
            for n in gql(READ, {"id": gid, "n": FILES})["theme"]["files"]["nodes"]}
    plan = []
    for f in FILES:
        local = io.open(os.path.join(BUILD, f), encoding="utf-8").read()
        if f not in have:
            print("  NEW     %7d B  %s" % (len(local.encode()), f))
            plan.append((f, local))
        elif have[f] == local:
            print("  same    %7d B  %s  (skipped)" % (len(local.encode()), f))
        else:
            print("  REPLACE %7d -> %7d B  %s"
                  % (len(have[f].encode()), len(local.encode()), f))
            plan.append((f, local))

    if not plan:
        print("\nnothing to do.")
        return 0
    if not a.write:
        print("\nDRY RUN. nothing written. re-run with --write")
        return 0

    for f, body in plan:
        r = gql(UPSERT, {"id": gid, "files": [{"filename": f,
                                               "body": {"type": "TEXT", "value": body}}]})
        r = r["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("themeFilesUpsert %s: %s" % (f, r["userErrors"]))
        print("  wrote %s  md5=%s" % (f, hashlib.md5(body.encode()).hexdigest()[:12]))
    print("\ndone. The theme's role was not touched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
