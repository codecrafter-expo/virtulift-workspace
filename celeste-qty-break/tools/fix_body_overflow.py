# -*- coding: utf-8 -*-
"""Stop <body> being a scroll container, which strands position:fixed on iOS.

THE BUG. assets/base.css declares:

    body { ... overflow-x: hidden; ... }

With html left at `overflow: visible`, setting ANY non-visible overflow on body
makes the other axis compute to `auto` - the live page reports
`body { overflow-x: hidden; overflow-y: auto }`. That makes <body> itself a
scroll container. On iOS Safari a `position: fixed` element inside a
scroll-container body is resolved against that box rather than the viewport, so
fixed chrome drifts and strands partway down the page: the sticky header lands
in the middle of the product image and the "Check Your Cart" bar floats over the
thumbnail strip. Desktop Chrome does not reproduce it, which is why it survives
desktop QA.

THE FIX. Put the horizontal guard on <html>, where overflow PROPAGATES TO THE
VIEWPORT and html does not become a scroll container in the problematic sense,
and leave body with `overflow-x: clip` - `clip` clips without creating a scroll
container, so body's overflow-y stays `visible`. Browsers too old for `clip`
drop that declaration and fall back on the html guard, so the horizontal-scroll
protection is never lost.

Usage:
  python fix_body_overflow.py <THEME_ID> [--write]
"""
import os, sys, json, argparse, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = "assets/base.css"

READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name
  files(first:5, filenames:$n){ nodes{ filename size checksumMd5
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""

OLD = "  overflow-x: hidden;"
NEW = ("  /* `overflow-x: hidden` here made BODY a scroll container (the other axis\n"
       "     computes to `auto`), and iOS Safari then resolves position:fixed against\n"
       "     that box instead of the viewport - the sticky header and the Check Your\n"
       "     Cart bar stranded mid-page. `clip` clips without creating a scroll\n"
       "     container; the guard itself now lives on html below, where overflow\n"
       "     propagates to the viewport. */\n"
       "  overflow-x: clip;")
HTML_GUARD = "\n/* Horizontal-scroll guard. On html it propagates to the viewport, so body is\n   left free of any scroll container and position:fixed keeps working on iOS. */\nhtml { overflow-x: hidden; }\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme_id")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    live = gql("{ themes(first:5, roles:[MAIN]){ nodes{ id name } } }")["themes"]["nodes"][0]
    live_id = live["id"].split("/")[-1]
    print(f"published theme now: {live_id}  {live['name']!r}")
    if a.theme_id != live_id:
        print(f"NOTE: targeting {a.theme_id}, which is NOT the published theme.")
    gid = f"gid://shopify/OnlineStoreTheme/{a.theme_id}"

    node = gql(READ, {"id": gid, "n": [ASSET]})["theme"]["files"]["nodes"]
    if not node:
        sys.exit(f"{ASSET} not found on theme {a.theme_id}")
    css = node[0]["body"]["content"]
    print(f"{ASSET}: {len(css):,} B  md5={node[0]['checksumMd5']}")

    if "overflow-x: clip" in css and "html { overflow-x: hidden; }" in css:
        print("already fixed - nothing to do.")
        return

    # the declaration must be the one inside the `body {` rule
    bi = css.find("\nbody {")
    if bi < 0:
        sys.exit("could not locate the `body {` rule")
    be = css.find("\n}", bi)
    block = css[bi:be]
    n = block.count(OLD)
    print(f"occurrences of '{OLD.strip()}' inside the body rule: {n}")
    if n != 1:
        sys.exit("expected exactly 1; inspect manually.")

    bdir = os.path.join(HERE, "..", "backup")
    os.makedirs(bdir, exist_ok=True)
    bak = os.path.join(bdir, f"LIVE-{a.theme_id}__base.ORIGINAL.css")
    if os.path.exists(bak):
        print(f"backup exists, keeping the first one: {bak}")
    else:
        with open(bak, "w", encoding="utf-8", newline="") as f:
            f.write(css)
        print(f"backup -> {bak}")

    out = css[:bi] + block.replace(OLD, NEW) + css[be:]
    out = out.rstrip("\n") + "\n" + HTML_GUARD

    print("  -  body { overflow-x: hidden }   (made body a scroll container)")
    print("  +  body { overflow-x: clip }     (clips, no scroll container)")
    print("  +  html { overflow-x: hidden }   (guard, propagates to viewport)")

    if not a.write:
        print("\nDRY RUN - nothing sent. Re-run with --write.")
        return

    r = gql(UPSERT, {"id": gid, "files": [{"filename": ASSET,
                                           "body": {"type": "TEXT", "value": out}}]})
    errs = r["themeFilesUpsert"]["userErrors"]
    if errs:
        sys.exit("userErrors: " + json.dumps(errs, indent=1))

    for _ in range(5):
        back = gql(READ, {"id": gid, "n": [ASSET]})["theme"]["files"]["nodes"][0]
        got = back["body"]["content"]
        if got == out:
            break
        time.sleep(3)
    print(f"verify: {'IDENTICAL' if got == out else 'DIFFERS'}  live={len(got):,}B "
          f"md5={back['checksumMd5']}")
    if got != out:
        sys.exit("read-back mismatch")
    print("OK")


if __name__ == "__main__":
    main()
