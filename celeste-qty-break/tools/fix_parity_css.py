# -*- coding: utf-8 -*-
"""Narrow the parity rule that hides PDP custom_liquid blocks by class SUBSTRING.

The live rule in assets/hl-pdp-parity.css is:

  body.hl-pdp-page #MainContent .shopdev
    [data-hl-block=custom_liquid]:has(.celeste-delivery,[class*=delivery],[class*=eta])
    { display:none !important }

`[class*=eta]` is a substring match, so it also catches __meta, __beta, __details,
__metadata — it silently hid the whole quantity-break block because one child had
class `clx-qb__meta`. Audited 2026-10-05 across all 63 JSON templates and every
custom_liquid block in the theme: NOTHING matches `[class*=delivery]`,
`[class*=eta]` or `.celeste-delivery`. The blocks this was written for are gone
(snippets/hl-pdp-parity.liquid now hides them by text content instead), so the
two substring matchers are pure landmine.

Keep `.celeste-delivery` — the explicit, intended target — and drop the rest.

Usage:
  python fix_parity_css.py <THEME_ID> [--write]
"""
import os, sys, json, argparse

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = "assets/hl-pdp-parity.css"
OLD = '[data-hl-block="custom_liquid"]:has(.celeste-delivery, [class*="delivery"], [class*="eta"])'
NEW = '[data-hl-block="custom_liquid"]:has(.celeste-delivery)'

READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name
  files(first:5, filenames:$n){ nodes{ filename size checksumMd5
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""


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

    d = gql(READ, {"id": gid, "n": [ASSET]})
    nodes = d["theme"]["files"]["nodes"]
    if not nodes:
        sys.exit(f"{ASSET} not found on theme {a.theme_id}")
    css = nodes[0]["body"]["content"]
    print(f"{ASSET}: {len(css):,} B  md5={nodes[0]['checksumMd5']}")

    n = css.count(OLD)
    print(f"occurrences of the over-broad selector: {n}")
    if n == 0:
        if NEW in css:
            print("already narrowed — nothing to do.")
            return
        sys.exit("selector not found and not already narrowed; inspect manually.")
    if n != 1:
        sys.exit(f"expected exactly 1 occurrence, found {n}; inspect manually.")

    bdir = os.path.join(HERE, "..", "backup")
    os.makedirs(bdir, exist_ok=True)
    bak = os.path.join(bdir, f"LIVE-{a.theme_id}__hl-pdp-parity.ORIGINAL.css")
    if os.path.exists(bak):
        print(f"backup exists, keeping the first one: {bak}")
    else:
        with open(bak, "w", encoding="utf-8", newline="") as f:
            f.write(css)
        print(f"backup -> {bak}")

    out = css.replace(OLD, NEW)
    delta = len(css) - len(out)
    print(f"  -  {OLD}")
    print(f"  +  {NEW}")
    print(f"bytes removed: {delta} (expected {len(OLD)-len(NEW)})")
    if delta != len(OLD) - len(NEW):
        sys.exit("unexpected byte delta; refusing.")

    if not a.write:
        print("\nDRY RUN — nothing sent. Re-run with --write.")
        return

    r = gql(UPSERT, {"id": gid, "files": [{"filename": ASSET,
                                           "body": {"type": "TEXT", "value": out}}]})
    errs = r["themeFilesUpsert"]["userErrors"]
    if errs:
        sys.exit("userErrors: " + json.dumps(errs, indent=1))

    # A read immediately after the upsert can still serve the pre-write body with
    # the NEW md5 already set, so a single check reports a false mismatch. Retry.
    import time
    for attempt in range(5):
        back = gql(READ, {"id": gid, "n": [ASSET]})["theme"]["files"]["nodes"][0]
        got = back["body"]["content"]
        if got == out:
            break
        time.sleep(3)
    print(f"verify: {'IDENTICAL' if got == out else 'DIFFERS'}  live={len(got):,}B "
          f"md5={back['checksumMd5']}  over-broad selector present: {OLD in got}")
    if got != out:
        sys.exit("read-back mismatch")
    print("OK")


if __name__ == "__main__":
    main()
