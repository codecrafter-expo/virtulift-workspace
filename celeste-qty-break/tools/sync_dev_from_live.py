"""Copy named files from the LIVE theme to the DEV theme so dev mirrors live outside the pack page. Writes to dev only
(refuses any MAIN target), backs up dev's current copies to backup/dev-sync/<stamp>/ first, reads back by MD5.

    python tools/sync_dev_from_live.py <file> [<file> ...]            # dry run: shows which differ
    python tools/sync_dev_from_live.py <file> [<file> ...] --write
"""
import sys, os, json, time, hashlib
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE, DEV = "146022301747", "146164154419"
Q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:50){ nodes { filename
       body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""


def files(theme, names):
    t = gql(Q, {"id": "gid://shopify/OnlineStoreTheme/%s" % theme, "n": names})["theme"]
    return t, {n["filename"]: n["body"]["content"] for n in t["files"]["nodes"] if n.get("body")}


def md5(s):
    return hashlib.md5((s or "").encode("utf-8")).hexdigest()


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not names:
        raise SystemExit(__doc__)
    lt, live = files(LIVE, names)
    dt, dev = files(DEV, names)
    if lt["role"] != "MAIN" or dt["role"] == "MAIN":
        raise SystemExit("REFUSED: expected live=MAIN and dev=unpublished (live %s, dev %s)" % (lt["role"], dt["role"]))
    todo = []
    for n in names:
        if n not in live:
            print("  not on live, skipped: %s" % n); continue
        same = md5(live[n]) == md5(dev.get(n))
        print("  %-48s live %s  dev %s  %s" % (n, md5(live[n])[:8], md5(dev.get(n))[:8], "same" if same else "DIFFERS"))
        if not same:
            todo.append(n)
    if "--write" not in sys.argv or not todo:
        print("  DRY RUN" if todo else "  nothing to do"); return
    bdir = os.path.join(ROOT, "backup", "dev-sync", time.strftime("%Y%m%d-%H%M%S"))
    for n in todo:
        if n in dev:
            p = os.path.join(bdir, n); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8", newline="").write(dev[n])
    m = """mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$f){
           upsertedThemeFiles { filename } userErrors { filename message } } }"""
    r = gql(m, {"id": "gid://shopify/OnlineStoreTheme/%s" % DEV, "f": [{"filename": n, "body": {"type": "TEXT", "value": live[n]}} for n in todo]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
    _, back = files(DEV, todo)
    bad = [n for n in todo if md5(back.get(n)) != md5(live[n])]
    print("  synced %d file(s) to dev, backup %s, read-back %s" % (len(todo), os.path.relpath(bdir, ROOT), "OK" if not bad else "MISMATCH %s" % bad))
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
