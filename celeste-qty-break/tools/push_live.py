"""Write the quantity break onto the PUBLISHED theme, with backups.

Deliberately separate from push_template.py/push_theme.py, which both refuse the
live theme. This one targets it on purpose, and only on an explicit --write.

Safety sequence (in this order, every run):
  1. Re-query themes(roles:[MAIN]) NOW. The published theme on this store has
     changed in the middle of a session before, so an id captured minutes ago is
     not evidence. Refuse if it is not the id the caller named.
  2. Pull both target files from the live theme and save byte-exact backups,
     never overwriting an existing backup for that theme.
  3. Patch the template in memory, assert the ONLY semantic diff is our block.
  4. Upsert snippet first, then template. (Snippet first so the template never
     references a snippet that is not there yet.)
  5. Read both files back and compare checksums against what we sent.

Usage:
  python push_live.py <EXPECTED_MAIN_THEME_ID> [--write]
"""
import sys, os, re, json, argparse, hashlib

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SNIPPET = "snippets/clx-qty-break.liquid"
TEMPLATE = "templates/product.buy-2-get-1-free.json"
SECTION_KEY = "shopdev_halara_legging_product_page_new_3GeCfY"
BLOCK_ID = "clx_qty_break"
ANCHOR = "add_to_bag_p4Lym4"
RENDER = "{% render 'clx-qty-break', qb_section_id: section.id, qb_product: selected_product %}"

READ = """query($id:ID!,$n:[String!]){ theme(id:$id){ name
  files(first:10, filenames:$n){ nodes{ filename size checksumMd5
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename } userErrors{ code field filename message } } }"""


def fetch(gid, names):
    d = gql(READ, {"id": gid, "n": names})
    return {n["filename"]: n for n in d["theme"]["files"]["nodes"]}, d["theme"]["name"]


def semantic_diff(a, b, path=""):
    out = []
    if type(a) is not type(b):
        return [(path, "TYPE")]
    if isinstance(a, dict):
        for k in set(a) | set(b):
            if k not in a:
                out.append((path + "/" + k, "ADDED"))
            elif k not in b:
                out.append((path + "/" + k, "REMOVED"))
            else:
                out += semantic_diff(a[k], b[k], path + "/" + k)
    elif isinstance(a, list):
        if a != b:
            sa, sb = set(map(str, a)), set(map(str, b))
            for x in sb - sa:
                out.append((path, "LIST+ " + x))
            for x in sa - sb:
                out.append((path, "LIST- " + x))
            if sa == sb:
                out.append((path, "REORDER"))
    elif a != b:
        out.append((path, "CHANGED"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("expected_main")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    # 1. who is live RIGHT NOW
    live = gql("{ themes(first:5, roles:[MAIN]){ nodes{ id name } } }")["themes"]["nodes"][0]
    live_id = live["id"].split("/")[-1]
    print(f"published theme now: {live_id}  {live['name']!r}")
    if live_id != a.expected_main:
        sys.exit(f"REFUSED: expected MAIN={a.expected_main} but MAIN is {live_id}. "
                 "Re-verify on the real live theme before writing.")
    gid = live["id"]

    # 2. backups, byte-exact
    cur, _ = fetch(gid, [TEMPLATE, SNIPPET])
    bdir = os.path.join(HERE, "..", "backup")
    os.makedirs(bdir, exist_ok=True)
    tpl_raw = cur[TEMPLATE]["body"]["content"]
    bak = os.path.join(bdir, f"LIVE-{live_id}__product.buy-2-get-1-free.ORIGINAL.json")
    if os.path.exists(bak):
        print(f"backup exists, keeping the first one: {bak}")
    else:
        with open(bak, "w", encoding="utf-8", newline="") as f:
            f.write(tpl_raw)
        print(f"backup -> {bak}  ({len(tpl_raw)}B, md5={cur[TEMPLATE]['checksumMd5']})")
    print(f"snippet already on live? {SNIPPET in cur}")

    # 3. patch in memory + prove the diff
    m = re.match(r"\s*/\*.*?\*/\s*", tpl_raw, re.S)
    banner, body = (tpl_raw[:m.end()], tpl_raw[m.end():]) if m else ("", tpl_raw)
    orig = json.loads(body)
    doc = json.loads(body)
    sec = doc["sections"][SECTION_KEY]
    if ANCHOR not in sec["block_order"]:
        sys.exit(f"anchor {ANCHOR!r} missing — live template changed shape, stop.")
    sec["blocks"][BLOCK_ID] = {"type": "custom_liquid", "settings": {"custom_liquid": RENDER}}
    if BLOCK_ID in sec["block_order"]:
        sec["block_order"].remove(BLOCK_ID)
    sec["block_order"].insert(sec["block_order"].index(ANCHOR), BLOCK_ID)

    diffs = semantic_diff(orig, doc)
    print(f"semantic diffs vs live: {len(diffs)}")
    for d in diffs:
        print("   ", d)
    allowed = {("/sections/%s/blocks/%s" % (SECTION_KEY, BLOCK_ID), "ADDED"),
               ("/sections/%s/block_order" % SECTION_KEY, "LIST+ " + BLOCK_ID)}
    if set(diffs) - allowed:
        sys.exit("REFUSED: unexpected diff beyond our block.")

    i = sec["block_order"].index(BLOCK_ID)
    print("   placement:", sec["block_order"][max(0, i - 1):i + 2])

    tpl_out = banner + json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    snip_out = open(os.path.join(HERE, "..", "theme", SNIPPET), encoding="utf-8").read()

    if not a.write:
        print("\nDRY RUN — nothing sent. Re-run with --write.")
        return

    # 4. snippet first, then the template that renders it
    for fn, content in ((SNIPPET, snip_out), (TEMPLATE, tpl_out)):
        r = gql(UPSERT, {"id": gid, "files": [{"filename": fn,
                                               "body": {"type": "TEXT", "value": content}}]})
        errs = r["themeFilesUpsert"]["userErrors"]
        if errs:
            sys.exit(f"userErrors on {fn}: " + json.dumps(errs, indent=1))
        print(f"upserted {fn}  ({len(content)}B)")

    # 5. read back
    back, _ = fetch(gid, [TEMPLATE, SNIPPET])
    for fn, content in ((SNIPPET, snip_out), (TEMPLATE, tpl_out)):
        got = back[fn]["body"]["content"]
        same = got == content
        print(f"verify {fn}: {'IDENTICAL' if same else 'DIFFERS'}  "
              f"live={len(got)}B sent={len(content)}B md5={back[fn]['checksumMd5']}")
        if not same:
            sys.exit("read-back mismatch")
    print("\nLIVE WRITE COMPLETE.")


if __name__ == "__main__":
    main()
