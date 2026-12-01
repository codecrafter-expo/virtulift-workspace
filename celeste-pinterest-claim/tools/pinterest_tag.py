"""Add, check or remove the Pinterest domain-verification tag on the LIVE Celeste theme.

Pinterest fetches the live domain and looks for the tag in <head>, so an unpublished
preview theme cannot satisfy it. This script therefore writes to the PUBLISHED theme -
which is exactly why it defaults to a dry run and prints a diff before it does anything.

Usage (from this folder):
    python tools/pinterest_tag.py --status
    python tools/pinterest_tag.py --apply
    python tools/pinterest_tag.py --remove --apply

It is idempotent: --apply on a theme that already carries the tag is a no-op.
Token comes from Claude Code/halara-pipeline/.env (SHOPIFY_ADMIN_TOKEN); nothing
secret is stored in this repo.
"""

import argparse
import difflib
import hashlib
import json
import os
import sys
import urllib.request

ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
FILENAME = "layout/theme.liquid"
VERIFY_TOKEN = "8d4381ad777c92a8b1ba628d92804180"

START = "      CELESTE:PINTEREST-CLAIM"
ANCHOR = '    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
BLOCK = (
    "    {%- comment -%}\n"
    "      CELESTE:PINTEREST-CLAIM - domain verification for the Pinterest business account.\n"
    "      Pinterest fetches the LIVE domain and looks for this exact tag in <head>, so it has\n"
    "      to sit on the published theme; a preview theme is never crawled. It renders nothing,\n"
    "      loads nothing and is invisible to shoppers. Added 2026-11-30 to claim celestelamour.com.\n"
    "      TO REMOVE: delete this comment and the meta line below. Nothing else references them.\n"
    "    {%- endcomment -%}\n"
    '    <meta name="p:domain_verify" content="' + VERIFY_TOKEN + '">\n'
)


def load_env():
    cfg = {}
    with open(ENV, "r", encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


CFG = load_env()
URL = "https://%s/admin/api/%s/graphql.json" % (
    CFG.get("SHOPIFY_SHOP", "5k20rb-1r.myshopify.com"),
    CFG.get("SHOPIFY_API_VERSION", "2025-07"),
)


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        URL,
        data=body,
        headers={"Content-Type": "application/json",
                 "X-Shopify-Access-Token": CFG["SHOPIFY_ADMIN_TOKEN"]},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        out = json.loads(r.read().decode())
    if "errors" in out:
        raise SystemExit("GraphQL errors: %s" % json.dumps(out["errors"])[:500])
    return out


def live_theme():
    """Resolve MAIN at call time. The published theme on this shop changes often -
    one resolved minutes earlier has silently gone stale mid-session before."""
    nodes = gql("{ themes(first:5, roles:[MAIN]) { nodes { id name } } }")["data"]["themes"]["nodes"]
    if len(nodes) != 1:
        raise SystemExit("expected exactly one MAIN theme, got %d" % len(nodes))
    return nodes[0]["id"], nodes[0]["name"]


def read_file(gid):
    q = ("query($id: ID!, $fn: [String!]) { theme(id: $id) { files(first: 1, filenames: $fn) "
         "{ nodes { filename checksumMd5 size body { ... on OnlineStoreThemeFileBodyText "
         "{ content } } } } } }")
    n = gql(q, {"id": gid, "fn": [FILENAME]})["data"]["theme"]["files"]["nodes"][0]
    return n["body"]["content"], n["checksumMd5"]


def write_file(gid, content):
    m = ("mutation($id: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) { "
         "themeFilesUpsert(themeId: $id, files: $files) { upsertedThemeFiles { filename } "
         "userErrors { filename code message } } }")
    res = gql(m, {"id": gid, "files": [{"filename": FILENAME,
                                        "body": {"type": "TEXT", "value": content}}]})
    errs = res["data"]["themeFilesUpsert"]["userErrors"]
    if errs:
        raise SystemExit("userErrors: %s" % json.dumps(errs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="actually write (default is a dry run)")
    ap.add_argument("--remove", action="store_true", help="strip the tag instead of adding it")
    ap.add_argument("--status", action="store_true", help="report only, never write")
    args = ap.parse_args()

    gid, name = live_theme()
    tid = gid.split("/")[-1]
    cur, md5 = read_file(gid)
    present = "p:domain_verify" in cur
    print("LIVE theme %s  %s" % (tid, name.encode("ascii", "replace").decode()))
    print("%s  md5=%s  bytes=%d" % (FILENAME, md5, len(cur.encode("utf-8"))))
    print("tag present: %s" % present)

    if args.status:
        return

    if args.remove:
        if not present:
            print("nothing to remove.")
            return
        new = cur.replace(BLOCK, "", 1)
        if new == cur:
            raise SystemExit("block not found verbatim - remove it by hand, do not guess")
    else:
        if present:
            print("already applied - no-op.")
            return
        if cur.count(ANCHOR) != 1:
            raise SystemExit("viewport anchor appears %d times - resolve by hand" % cur.count(ANCHOR))
        new = cur.replace(ANCHOR, ANCHOR + BLOCK, 1)

    diff = list(difflib.unified_diff(cur.splitlines(True), new.splitlines(True),
                                     "live/" + FILENAME, "patched/" + FILENAME))
    sys.stdout.write("".join(diff))
    hunks = sum(1 for ln in diff if ln.startswith("@@"))
    if hunks != 1:
        raise SystemExit("expected exactly 1 hunk, got %d - refusing to write" % hunks)

    if not args.apply:
        print("\nDRY RUN - pass --apply to write this to the live theme.")
        return

    want = hashlib.md5(new.encode("utf-8")).hexdigest()
    write_file(gid, new)
    _, got = read_file(gid)
    print("\nwrote %s  want=%s got=%s  %s" % (FILENAME, want, got,
                                              "MATCH" if want == got else "MISMATCH"))
    if want != got:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
