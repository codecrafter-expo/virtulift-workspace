"""Deploy the True Classic pack widget to its OWN page only (owner, 2026-10-06: "that copy should be the only page that
implements this ... all other pages should have their original versions").

Writes exactly these files, never anything else:
  snippets/clx-pack.liquid            the widget (from theme/snippets/clx-pack.liquid)
  snippets/clx-pack-gallery.liquid    the pack page's gallery module (rendered by the widget only when the render call
                                      carries pk_features containing 'gallery')
  snippets/clx-pack-guide.liquid      TC's Length "Compare" pop-up + tile "Size Guide" for leggings ('guide')
  snippets/clx-pack-options.liquid    TC's Size / Length rows + the desktop layout fixes ('options')
  sections/clx-pack-boot.liquid       hides the gallery until the pack's photos are painted on ?pack= links
  templates/product.tc-pack.json      a copy of the theme's CURRENT templates/product.buy-2-get-1-free.json whose
                                      quantity block renders clx-pack (with pk_features) instead of clx-qty-break, with
                                      the boot section first
templates/product.buy-2-get-1-free.json is read, never written, so every other product keeps its original widget.
The copy product (7999863226419, /products/ultrasculpt-high-rise-pocket-legging-packs) is the only product assigned
templateSuffix "tc-pack". The gallery's pack photos (assets/clx-pack-us-hero-*.jpg) are uploaded separately:
tools/upload_pack_assets.py <theme_id> --gallery --write.

    python tools/push_tc_pack.py <theme_id>                                  # dry run
    python tools/push_tc_pack.py <theme_id> --write [--i-know-this-is-live]
"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_TPL, DST_TPL = "templates/product.buy-2-get-1-free.json", "templates/product.tc-pack.json"
LOCAL = {   # theme filename -> local source
    "snippets/clx-pack.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack.liquid"),
    "snippets/clx-pack-gallery.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-gallery.liquid"),
    "sections/clx-pack-boot.liquid": os.path.join(ROOT, "theme", "sections", "clx-pack-boot.liquid"),
    "snippets/clx-pack-guide.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-guide.liquid"),
    "snippets/clx-pack-tcgallery.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-tcgallery.liquid"),
    "snippets/clx-pack-options.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-options.liquid"),
}
COPY_HANDLE = "ultrasculpt-high-rise-pocket-legging-packs"
CALL = "{% render 'clx-pack', pk_section_id: section.id, pk_handles: '" + COPY_HANDLE + "', pk_features: 'gallery,packpage,guide,tcgallery,options', pk_default_tier: 6 %}"
# the pack page's fit tip said "size up for more compression" - backwards (a bigger size compresses less) and at odds with
# the Size Guide; corrected on this template only (2026-10-06). The original PDPs keep their own text.
FIT_FIX = ("size up for more compression", "size down for more compression")
BOOT_ID, BOOT_TYPE = "clx_pack_boot", "clx-pack-boot"


def fetch(gid, fn):
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:2){ nodes {
           body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    t = gql(q, {"id": gid, "n": [fn]})["theme"]
    n = t["files"]["nodes"]
    return t, (n[0]["body"]["content"] if n else None)


def build_template(src):
    m = re.match(r"\s*/\*.*?\*/\s*", src, re.S)
    head, body = (src[:m.end()], src[m.end():]) if m else ("", src)
    data = json.loads(body)
    hits = 0
    for sec in data.get("sections", {}).values():
        for bid, blk in (sec.get("blocks") or {}).items():
            liquid = (blk.get("settings") or {}).get("custom_liquid", "")
            if blk.get("type") == "custom_liquid" and re.search(r"render '(clx-qty-break|clx-pack)'", liquid):
                blk["settings"]["custom_liquid"] = CALL
                hits += 1
    if hits != 1:
        raise SystemExit("expected exactly one quantity block in %s, found %d - aborting" % (SRC_TPL, hits))
    for sec in data.get("sections", {}).values():
        for bid, blk in (sec.get("blocks") or {}).items():
            liquid = (blk.get("settings") or {}).get("custom_liquid", "")
            if blk.get("type") == "custom_liquid" and FIT_FIX[0] in liquid:
                blk["settings"]["custom_liquid"] = liquid.replace(*FIT_FIX)
    data["sections"][BOOT_ID] = {"type": BOOT_TYPE, "settings": {"default_tier": "6"}}   # = pk_default_tier above
    data["order"] = [BOOT_ID] + [s for s in data["order"] if s != BOOT_ID]
    return head + json.dumps(data, indent=2, ensure_ascii=False)


def norm(s):
    return (s or "").replace("\r\n", "\n")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme = sys.argv[1]
    write, live_ok = "--write" in sys.argv, "--i-know-this-is-live" in sys.argv
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme
    meta, src = fetch(gid, SRC_TPL)
    print("theme %s  role=%s  name=%r" % (theme, meta["role"], meta["name"]))
    if meta["role"] == "MAIN" and not live_ok:
        raise SystemExit("REFUSED: published theme. Re-run with --i-know-this-is-live once the owner has said to ship.")
    if src is None:
        raise SystemExit(SRC_TPL + " not found")
    tpl = build_template(src)
    want = {fn: open(p, encoding="utf-8").read() for fn, p in LOCAL.items()}
    files = []
    # the section and snippets go first: the template names the boot section, so it must exist when the template lands
    for fn, body in want.items():
        _, cur = fetch(gid, fn)
        if norm(cur) != norm(body):
            files.append({"filename": fn, "body": {"type": "TEXT", "value": body}})
    _, cur_tpl = fetch(gid, DST_TPL)
    if cur_tpl != tpl:
        files.append({"filename": DST_TPL, "body": {"type": "TEXT", "value": tpl}})
    print("  would write:", [f["filename"] for f in files] or "nothing (already current)")
    print("  never writes:", SRC_TPL)
    if not write or not files:
        print("  DRY RUN" if not write else "  nothing to do"); return
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){
           upsertedThemeFiles { filename } userErrors { filename message } } }"""
    code = [f for f in files if f["filename"] != DST_TPL]
    for batch in ([code] if code else []) + ([[f for f in files if f["filename"] == DST_TPL]] if len(files) > len(code) else []):
        r = gql(m, {"id": gid, "files": batch})["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
        print("  upserted:", [f["filename"] for f in r["upsertedThemeFiles"]])
    ok = True
    for fn, body in want.items():
        _, back = fetch(gid, fn)
        ok = ok and norm(back) == norm(body)
    _, back_t = fetch(gid, DST_TPL); _, back_src = fetch(gid, SRC_TPL)
    ok = ok and (CALL in (back_t or "").replace("\\u0027", "'").replace('\\"', '"') or json.dumps(CALL)[1:-1] in (back_t or "")) \
        and BOOT_TYPE in (back_t or "") and back_src == src
    print("  read-back: snippets + boot section match, tc-pack template renders clx-pack with features, %s untouched = %s" % (SRC_TPL, ok))
    if not ok:
        raise SystemExit("READ-BACK MISMATCH")


if __name__ == "__main__":
    main()
