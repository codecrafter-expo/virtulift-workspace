# -*- coding: utf-8 -*-
"""Write build/ onto an UNPUBLISHED theme. Refuses the published one, always.

    python tools/push.py <THEME_ID> [--write]

The guard is the same one celeste-qty-break/tools/push_stage.py uses: re-query
themes(roles:[MAIN]) at run time and abort if the target is that id, so an id typed
from memory can never become a live write. Standing order, owner 2026-10-06:
stage, send the preview URL, wait.
"""
import argparse, hashlib, io, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(HERE, "build")
BACKUP = os.path.join(HERE, "backup")

FILES = [
    "sections/clx-square-pdp.liquid",
    "snippets/clx-square-pdp-styles.liquid",
    "snippets/clx-sq-icon.liquid",
    "templates/product.square-hero.json",
    "templates/product.square-hero-v2.json",
    "templates/product.square-hero-v3.json",
    "assets/sb-cart.js",
    "layout/theme.liquid",
]

MAIN = "{ themes(first:10, roles:[MAIN]){ nodes{ id name } } }"
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
  files(first:20, filenames:$n){ nodes{ filename size
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""


def md5(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    gid = "gid://shopify/OnlineStoreTheme/%s" % a.theme

    live_ids = [n["id"].split("/")[-1] for n in gql(MAIN)["themes"]["nodes"]]
    print("published theme right now: %s" % ", ".join(live_ids))
    if a.theme in live_ids:
        raise SystemExit("REFUSED: %s is the PUBLISHED theme." % a.theme)

    t = gql(READ, {"id": gid, "n": FILES})["theme"]
    if not t:
        raise SystemExit("REFUSED: theme %s not found" % a.theme)
    if t["role"] == "MAIN":
        raise SystemExit("REFUSED: theme %s reports role=MAIN" % a.theme)
    print("target: %s  role=%s  %r\n" % (a.theme, t["role"], t["name"]))

    remote = {n["filename"]: (n.get("body") or {}).get("content") for n in t["files"]["nodes"]}
    payload = []
    for fn in FILES:
        new = io.open(os.path.join(BUILD, fn), encoding="utf-8").read()
        old = remote.get(fn)
        if old is None:
            print("  NEW      %7d B  %s" % (len(new.encode("utf-8")), fn))
        elif md5(old) == md5(new):
            print("  same     %7d B  %s  (skipped)" % (len(new.encode("utf-8")), fn))
            continue
        else:
            os.makedirs(BACKUP, exist_ok=True)
            bk = os.path.join(BACKUP, "%s__%s" % (a.theme, fn.replace("/", "__")))
            if not os.path.exists(bk):
                io.open(bk, "w", encoding="utf-8", newline="").write(old)
            print("  REPLACE  %7d -> %7d B  %s  (backup: %s)"
                  % (len(old.encode("utf-8")), len(new.encode("utf-8")), fn, os.path.basename(bk)))
        payload.append({"filename": fn, "body": {"type": "TEXT", "value": new}})

    if not payload:
        print("\nnothing to do.")
        return
    if not a.write:
        print("\nDRY RUN. Re-run with --write to upload %d file(s)." % len(payload))
        return

    r = gql(UPSERT, {"id": gid, "files": payload})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("themeFilesUpsert errors: %s" % r["userErrors"])
    print("\nupserted: %s" % ", ".join(f["filename"] for f in r["upsertedThemeFiles"]))


if __name__ == "__main__":
    main()
