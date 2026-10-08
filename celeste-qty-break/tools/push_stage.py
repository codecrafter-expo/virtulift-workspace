# -*- coding: utf-8 -*-
"""Write the quantity-break snippet to an UNPUBLISHED theme. Refuses the live one.

The sibling push_live.py targets the published theme on purpose. This one is its
opposite and exists so staging a change can never be the thing that touches the
storefront: it re-queries themes(roles:[MAIN]) at run time and aborts if the
target is that id, so an id typed from memory cannot become a live write.

Standing order from the owner, 2026-10-06: stage, send the preview URL, wait.

  python tools/push_stage.py <THEME_ID> <local_file> <theme_filename> [--write]
"""
import argparse
import hashlib
import os
import sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "..", "backup")

MAIN = "{ themes(first:5, roles:[MAIN]){ nodes{ id name } } }"
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
  files(first:10, filenames:$n){ nodes{ filename size checksumMd5
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("local")
    ap.add_argument("remote")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    gid = "gid://shopify/OnlineStoreTheme/%s" % a.theme

    # 1. the live theme is not a valid target for this script, ever
    live = gql(MAIN)["themes"]["nodes"]
    live_ids = [n["id"].split("/")[-1] for n in live]
    print("live theme right now: %s" % ", ".join(live_ids))
    if a.theme in live_ids:
        raise SystemExit("REFUSED: %s is the PUBLISHED theme. Use push_live.py, "
                         "and only with the owner's approval." % a.theme)

    t = gql(READ, {"id": gid, "n": [a.remote]})["theme"]
    if not t:
        raise SystemExit("REFUSED: theme %s not found" % a.theme)
    if t["role"] == "MAIN":
        raise SystemExit("REFUSED: theme %s reports role=MAIN" % a.theme)
    print("target: %s  role=%s  name=%r" % (a.theme, t["role"], t["name"]))

    new = open(a.local, encoding="utf-8").read()
    new_md5 = hashlib.md5(new.encode("utf-8")).hexdigest()

    nodes = {n["filename"]: n for n in t["files"]["nodes"]}
    cur = nodes.get(a.remote)
    if cur and cur.get("body"):
        old = cur["body"]["content"]
        old_md5 = hashlib.md5(old.encode("utf-8")).hexdigest()
        print("remote now : %7d B  md5=%s" % (len(old.encode()), old_md5))
        os.makedirs(BACKUP, exist_ok=True)
        bk = os.path.join(BACKUP, "STAGE-%s__%s.PRE-GENERALISE.liquid"
                          % (a.theme, a.remote.replace("/", "__")))
        if not os.path.exists(bk):
            with open(bk, "w", encoding="utf-8", newline="") as f:
                f.write(old)
            print("backup     : %s" % bk)
        else:
            print("backup     : already exists, kept  %s" % bk)
        if old_md5 == new_md5:
            print("identical - nothing to do")
            return
    else:
        print("remote now : (absent)")

    print("local      : %7d B  md5=%s" % (len(new.encode()), new_md5))

    if not a.write:
        print("\nDRY RUN. Re-run with --write to upsert.")
        return

    r = gql(UPSERT, {"id": gid, "files": [{"filename": a.remote,
                                           "body": {"type": "TEXT", "value": new}}]})
    res = r["themeFilesUpsert"]
    if res.get("userErrors"):
        for e in res["userErrors"]:
            print("  ERROR %s %s: %s" % (e.get("code"), e.get("filename"), e.get("message")))
        raise SystemExit("upsert reported errors")
    print("upserted   : %s" % [f["filename"] for f in res["upsertedThemeFiles"]])

    # 5. read back - an upsert that reports success has still returned the old
    #    bytes before, so the checksum is the only evidence that counts
    back = gql(READ, {"id": gid, "n": [a.remote]})["theme"]["files"]["nodes"]
    got = {n["filename"]: n for n in back}.get(a.remote)
    if not got or not got.get("body"):
        raise SystemExit("VERIFY FAILED: cannot read the file back")
    got_md5 = hashlib.md5(got["body"]["content"].encode("utf-8")).hexdigest()
    print("read back  : %7d B  md5=%s  %s"
          % (len(got["body"]["content"].encode()), got_md5,
             "MATCH" if got_md5 == new_md5 else "MISMATCH"))
    if got_md5 != new_md5:
        raise SystemExit("VERIFY FAILED")
    print("\nOK. Nothing on the live theme was touched.")


if __name__ == "__main__":
    main()
