"""Upsert exactly ONE theme file from this repo to a theme. For parallel work on the dev theme.

tools/push_tc_pack.py writes the whole pack file set, so two people (or two agents) running it at
once overwrite each other's in-flight snippets. This writes one named file and nothing else.

    python tools/push_one.py <theme_id> snippets/clx-pack-sizechart.liquid
    python tools/push_one.py <theme_id> snippets/clx-pack-family.liquid --write

Refuses the published theme outright - there is no override. Live deploys go through
tools/push_tc_pack.py, after the owner has seen a preview and said so.
"""
import sys, os, json

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# theme filename -> local path. Anything not listed here cannot be pushed by this tool.
ALLOWED = {
    "snippets/clx-pack.liquid": "theme/snippets/clx-pack.liquid",
    "snippets/clx-pack-gallery.liquid": "theme/snippets/clx-pack-gallery.liquid",
    "snippets/clx-pack-guide.liquid": "theme/snippets/clx-pack-guide.liquid",
    "snippets/clx-pack-tcgallery.liquid": "theme/snippets/clx-pack-tcgallery.liquid",
    "snippets/clx-pack-options.liquid": "theme/snippets/clx-pack-options.liquid",
    "snippets/clx-pack-sizechart.liquid": "theme/snippets/clx-pack-sizechart.liquid",
    "snippets/clx-pack-family.liquid": "theme/snippets/clx-pack-family.liquid",
    "snippets/clx-pack-avail.liquid": "theme/snippets/clx-pack-avail.liquid",
    "sections/clx-pack-boot.liquid": "theme/sections/clx-pack-boot.liquid",
}


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    theme, fn = sys.argv[1], sys.argv[2]
    write = "--write" in sys.argv
    if fn not in ALLOWED:
        raise SystemExit("not pushable by this tool: %s\nallowed:\n  %s" % (fn, "\n  ".join(sorted(ALLOWED))))
    local = os.path.join(ROOT, ALLOWED[fn].replace("/", os.sep))
    if not os.path.exists(local):
        raise SystemExit("missing local file: " + local)
    body = open(local, encoding="utf-8").read()
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:2){ nodes{
           body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    t = gql(q, {"id": gid, "n": [fn]})["theme"]
    print("theme %s  role=%s  name=%r" % (theme, t["role"], t["name"]))
    if t["role"] == "MAIN":
        raise SystemExit("REFUSED: published theme. Use tools/push_tc_pack.py once the owner has approved a live push.")
    nodes = t["files"]["nodes"]
    cur = nodes[0]["body"]["content"] if nodes else None
    norm = lambda s: (s or "").replace("\r\n", "\n")
    if norm(cur) == norm(body):
        print("  already current - nothing to do")
        return
    print("  would write %s  (%d bytes, was %s)" % (fn, len(body), "absent" if cur is None else "%d bytes" % len(cur)))
    if not write:
        print("  DRY RUN")
        return
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){
           upsertedThemeFiles{ filename } userErrors{ filename message } } }"""
    r = gql(m, {"id": gid, "files": [{"filename": fn, "body": {"type": "TEXT", "value": body}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
    t2 = gql(q, {"id": gid, "n": [fn]})["theme"]
    back = t2["files"]["nodes"][0]["body"]["content"]
    ok = norm(back) == norm(body)
    print("  upserted %s  read-back matches = %s" % (fn, ok))
    if not ok:
        raise SystemExit("READ-BACK MISMATCH")


if __name__ == "__main__":
    main()
