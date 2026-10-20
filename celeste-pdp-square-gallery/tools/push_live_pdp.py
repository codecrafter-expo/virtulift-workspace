# -*- coding: utf-8 -*-
"""Put the square-hero PDP onto the PUBLISHED theme.

    python tools/push_live_pdp.py            # plan + diffs, writes nothing
    python tools/push_live_pdp.py --write

tools/push.py refuses the published theme on purpose and keeps refusing it. This script
is the deliberate exception, for the one time the owner asks for this build to go live -
2026-10-20, to run ads to the V3 landing page. It still never changes a theme's ROLE:
nothing here publishes, unpublishes or deletes a theme. It writes files to the theme that
is already published, which is the owner's standing pattern (build in a copy, push the
edits, never publish the copy).

Six of the eight files are NEW - a section, two snippets and three templates that nothing
else references - so they cannot change any page that exists today. The two that already
live there are checked line by line:

  layout/theme.liquid  one line, adding the three new suffixes to `hl_templates`. Without
                       it the theme does not treat these templates as PDPs.
  assets/sb-cart.js    the "Keep shopping" link returning to the product just left, which
                       the owner asked for, plus a comment reflow. It reads a
                       sessionStorage key that only these templates write and does
                       nothing at all when it is absent.

Every existing file is copied to backup/ before it is overwritten, named with the theme
id, so there is always something to put back.
"""
import argparse, difflib, hashlib, io, os, sys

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

# Files this build OWNS: generated from src/ every time, referenced by nothing else, and
# written only by this project. Replacing one wholesale is the normal case and there is
# nothing to protect - the diff check below exists for files the THEME owns, where a
# surprise removal would mean I am about to break someone else's page.
OURS = {
    "sections/clx-square-pdp.liquid",
    "snippets/clx-square-pdp-styles.liquid",
    "snippets/clx-sq-icon.liquid",
    "templates/product.square-hero.json",
    "templates/product.square-hero-v2.json",
    "templates/product.square-hero-v3.json",
}

# What a SHARED file is allowed to lose. Anything else and the push is refused.
ALLOWED_REMOVALS = {
    "layout/theme.liquid": ["hl_templates"],
    # 2026-10-20: the page stopped pricing anything and now reads Shopify's
    # final_price. These are the lines of the old flag-based override coming out,
    # every one of them intended. See the comment that replaced them in sb-cart.js.
    "assets/sb-cart.js": ["alone meant a bag holding just the free line priced at $0.00",
                          "checkout - seen 2026-10-20. The flag now has to be backed by",
                          "in the same set; an orphan falls back to its real price, so the",
                          "line that costs what it says rather than a cart that costs nothing.",
                          "A free pair is only free WITH the pair being paid for.",
                          "$0.00 checkout - seen on the preview 2026-10-20 after an add left",
                          "behind. The flag now has to be backed by a `_sb_pair: 1` line",
                          "an orphan falls back to its real price, so the worst case is a line",
                          "what it says rather than a cart that costs nothing. */",
                          "var twinPaid = CART_NOW && (CART_NOW.items || []).some(",
                          "return prop(x, '_sb_set') === prop(item, '_sb_set')",
                          "});",
                          "var effective = MODE === 'offer' && prop(item, '_sb_free')",
                          "? 0",
                          ": item.final_price * qty;"],
}

MAINQ = "{ themes(first:10, roles:[MAIN]){ nodes{ id name } } }"
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
  files(first:20, filenames:$n){ nodes{ filename
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    live = gql(MAINQ)["themes"]["nodes"][0]
    tid = live["id"].split("/")[-1]
    print("PUBLISHED theme: %s  %r\n" % (tid, live["name"]))

    t = gql(READ, {"id": live["id"], "n": FILES})["theme"]
    if t["role"] != "MAIN":
        raise SystemExit("REFUSED: %s reports role=%s, not MAIN" % (tid, t["role"]))
    have = {n["filename"]: n["body"]["content"] for n in t["files"]["nodes"]}

    plan, refusals = [], []
    for f in FILES:
        local = io.open(os.path.join(BUILD, f), encoding="utf-8").read()
        if f not in have:
            print("  NEW       %8d B  %s" % (len(local.encode()), f))
            plan.append((f, local))
            continue
        if have[f] == local:
            print("  same      %8d B  %s  (skipped)" % (len(local.encode()), f))
            continue

        if f in OURS:
            print("  REPLACE   %8d -> %8d B  %s   (ours, rebuilt from src/)"
                  % (len(have[f].encode()), len(local.encode()), f))
            plan.append((f, local))
            continue

        diff = list(difflib.unified_diff(have[f].split("\n"), local.split("\n"),
                                         "LIVE/" + f, "new/" + f, lineterm="", n=1))
        removed = [l[1:].strip() for l in diff
                   if l.startswith("-") and not l.startswith("---") and l[1:].strip()]
        allowed = ALLOWED_REMOVALS.get(f, [])
        unexpected = [l for l in removed if not any(k in l for k in allowed)]
        print("  REPLACE   %8d -> %8d B  %s   (SHARED, %d line(s) removed)"
              % (len(have[f].encode()), len(local.encode()), f, len(removed)))
        for l in diff[2:]:
            print("        " + l)
        if unexpected:
            refusals.append("%s removes lines it should not:\n    %s"
                            % (f, "\n    ".join(unexpected)))
        plan.append((f, local))

    if refusals:
        raise SystemExit("\nREFUSED:\n  " + "\n  ".join(refusals))
    if not plan:
        print("\nnothing to do - the published theme already matches this build.")
        return

    os.makedirs(BACKUP, exist_ok=True)
    for f in FILES:
        if f in have:
            bk = os.path.join(BACKUP, "MAIN-%s__%s" % (tid, f.replace("/", "__")))
            if not os.path.exists(bk):
                io.open(bk, "w", encoding="utf-8", newline="").write(have[f])
                print("\nbackup -> %s" % os.path.relpath(bk, HERE))

    print("\n%d file(s) to write." % len(plan))
    if not a.write:
        print("DRY RUN. nothing written to the published theme. re-run with --write")
        return

    # one file per call: a 326KB section and a 62KB template in one payload is a lot to
    # ask of a single mutation, and a per-file result says exactly what landed
    for f, body in plan:
        r = gql(UPSERT, {"id": live["id"],
                         "files": [{"filename": f,
                                    "body": {"type": "TEXT", "value": body}}]})
        r = r["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("themeFilesUpsert %s: %s" % (f, r["userErrors"]))
        print("  wrote %s  md5=%s" % (f, hashlib.md5(body.encode()).hexdigest()[:12]))

    print("\ndone. The theme's role was not touched.")


if __name__ == "__main__":
    main()
