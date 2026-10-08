"""Read-only: download theme files into audit/pull/<theme_id>/<filename> and print size + MD5 for each.

    python tools/pull_theme_files.py <theme_id> <filename> [<filename> ...]
"""
import sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    theme, names = sys.argv[1], sys.argv[2:]
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:50){ nodes { filename size
           body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    t = gql(q, {"id": "gid://shopify/OnlineStoreTheme/%s" % theme, "n": names})["theme"]
    print("theme %s  role=%s  name=%r" % (theme, t["role"], t["name"]))
    got = {n["filename"]: n for n in t["files"]["nodes"]}
    for fn in names:
        n = got.get(fn)
        if not n or not n.get("body"):
            print("  MISSING   %s" % fn); continue
        body = n["body"]["content"]
        out = os.path.join(ROOT, "audit", "pull", theme, fn)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="") as f:
            f.write(body)
        print("  %7d  %s  %s" % (len(body.encode("utf-8")), hashlib.md5(body.encode("utf-8")).hexdigest(), fn))


if __name__ == "__main__":
    main()
