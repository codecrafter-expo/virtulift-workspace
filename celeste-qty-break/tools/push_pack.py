"""Push clx-pack.liquid to a theme and point the PDP block at it.

Writes `snippets/clx-pack.liquid` and rewrites the single `clx_qty_break`
custom_liquid block in templates/product.buy-2-get-1-free.json so it renders
`clx-pack` instead of `clx-qty-break`.

REFUSES the published theme unless --i-know-this-is-live is passed, because the
standing order on this store is: never publish or write to a live Celeste theme
unasked.

Usage:
    python tools/push_pack.py <theme_id>            # dry run: shows the diff
    python tools/push_pack.py <theme_id> --write
    python tools/push_pack.py <theme_id> --write --revert   # back to clx-qty-break
"""
import sys, os, json, re, difflib

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIPPET_SRC = os.path.join(ROOT, "theme", "snippets", "clx-pack.liquid")
BACKUP_DIR = os.path.join(ROOT, "backup")
TEMPLATE = "templates/product.buy-2-get-1-free.json"
SNIPPET = "snippets/clx-pack.liquid"

OLD_CALL = "{% render 'clx-qty-break', qb_section_id: section.id, qb_product: selected_product %}"
# selected_product is nil inside a custom_liquid setting (verified 2026-10-05 with a
# render probe), so we do not pass it; the snippet falls back to the global `product`.
NEW_CALL = "{% render 'clx-pack', pk_section_id: section.id %}"


def fetch(theme_gid, filename):
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role
      files(filenames:$n, first:3){ nodes { filename
        body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    d = gql(q, {"id": theme_gid, "n": [filename]})["theme"]
    nodes = d["files"]["nodes"]
    return d, (nodes[0]["body"]["content"] if nodes else None)


def upsert(theme_gid, files):
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId:$id, files:$files){
        upsertedThemeFiles { filename } userErrors { filename message } } }"""
    r = gql(m, {"id": theme_gid, "files": files})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"], indent=1))
    return [f["filename"] for f in r["upsertedThemeFiles"]]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme_id = sys.argv[1].strip()
    write = "--write" in sys.argv
    revert = "--revert" in sys.argv
    force_live = "--i-know-this-is-live" in sys.argv
    gid = f"gid://shopify/OnlineStoreTheme/{theme_id}"

    meta, tpl = fetch(gid, TEMPLATE)
    print(f"theme {theme_id}  role={meta['role']}  name={meta['name']!r}")
    if meta["role"] == "MAIN" and not force_live:
        raise SystemExit(
            "\nREFUSED: that is the PUBLISHED theme.\n"
            "Standing order on this store is to never write to a live Celeste theme unasked.\n"
            "Re-run with --i-know-this-is-live only after the owner has said to ship it."
        )
    if tpl is None:
        raise SystemExit(f"{TEMPLATE} not found on that theme")

    want_from, want_to = (NEW_CALL, OLD_CALL) if revert else (OLD_CALL, NEW_CALL)
    enc_from = json.dumps(want_from)[1:-1]
    enc_to = json.dumps(want_to)[1:-1]

    n = tpl.count(enc_from)
    if n != 1:
        already = tpl.count(enc_to)
        if already == 1:
            print(f"  template already points at {'clx-qty-break' if revert else 'clx-pack'} - nothing to do")
            new_tpl = tpl
        else:
            raise SystemExit(f"  expected exactly 1 occurrence of the render call, found {n} "
                             f"(and {already} of the target). Aborting rather than guessing.")
    else:
        new_tpl = tpl.replace(enc_from, enc_to)

    os.makedirs(BACKUP_DIR, exist_ok=True)
    bpath = os.path.join(BACKUP_DIR, f"{theme_id}__product.buy-2-get-1-free.BEFORE-PACK.json")
    if not os.path.exists(bpath):
        with open(bpath, "w", encoding="utf-8", newline="") as fh:
            fh.write(tpl)
        print(f"  backup written -> {os.path.relpath(bpath, ROOT)}")
    else:
        print(f"  backup already exists -> {os.path.relpath(bpath, ROOT)} (kept)")

    snippet = open(SNIPPET_SRC, encoding="utf-8").read()
    _, live_snip = fetch(gid, SNIPPET)
    snip_changed = (live_snip or "").replace("\r\n", "\n") != snippet.replace("\r\n", "\n")

    print(f"\n  {SNIPPET}: {len(snippet)} bytes, "
          f"{'CHANGED' if snip_changed else 'identical - will skip'}")
    if new_tpl != tpl:
        for line in difflib.unified_diff(
                [enc_from], [enc_to], "block (before)", "block (after)", lineterm="", n=0):
            print("   " + line)

    if not write:
        print("\n  DRY RUN - nothing sent. Re-run with --write.")
        return

    files = [{"filename": TEMPLATE, "body": {"type": "TEXT", "value": new_tpl}}]
    if snip_changed:
        files.insert(0, {"filename": SNIPPET, "body": {"type": "TEXT", "value": snippet}})
    done = upsert(gid, files)
    print("\n  upserted:", ", ".join(done))

    # read back, so "it pushed" is never assumed
    _, back_t = fetch(gid, TEMPLATE)
    _, back_s = fetch(gid, SNIPPET)
    ok_t = enc_to in back_t
    ok_s = (back_s or "").replace("\r\n", "\n") == snippet.replace("\r\n", "\n")
    print(f"  read-back: template points at target = {ok_t}; snippet matches source = {ok_s}")
    if not (ok_t and ok_s):
        raise SystemExit("READ-BACK MISMATCH - investigate before trusting this theme.")
    print(f"\n  preview: https://celestelamour.com/products/"
          f"ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id={theme_id}")


if __name__ == "__main__":
    main()
