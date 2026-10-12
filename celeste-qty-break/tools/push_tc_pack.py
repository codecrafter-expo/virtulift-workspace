"""Deploy the True Classic pack widget to ONE pack page, named by a config id.

Every page is `config/pages/<id>.json`; its `deploy` block is the whole contract:

    src_template   read, NEVER written - the donor template every other PDP keeps using
    dst_template   this pack page's own template, built from src_template
    handle         the UNLISTED COPY product that carries dst_template's suffix
    features       pk_features csv passed to the widget
    default_tier   the tier the page opens on (mirrored into the boot section's setting)
    fit_fix        [wrong, right] - a copy correction applied to dst_template only, or null

Writes exactly these files, never anything else:
  snippets/clx-pack*.liquid           the widget + its feature modules (shared by every pack page)
  sections/clx-pack-boot.liquid       hides the gallery until the pack's photos are painted
  <dst_template>                      a copy of the theme's CURRENT <src_template> whose quantity
                                      block renders clx-pack instead of clx-qty-break, boot first

<src_template> is read, never written, so every other product keeps its original widget. The pack
photos (assets/clx-pack-*.jpg) are uploaded separately: tools/upload_pack_assets.py <theme_id>
--gallery --write.

    python tools/push_tc_pack.py <theme_id>                                   # dry run, straight-pack
    python tools/push_tc_pack.py <theme_id> --page plus-pack                  # dry run, another page
    python tools/push_tc_pack.py <theme_id> --page <id> --write [--i-know-this-is-live]
"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL = {   # theme filename -> local source. Shared by every pack page.
    "snippets/clx-pack.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack.liquid"),
    "snippets/clx-pack-gallery.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-gallery.liquid"),
    "sections/clx-pack-boot.liquid": os.path.join(ROOT, "theme", "sections", "clx-pack-boot.liquid"),
    "snippets/clx-pack-guide.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-guide.liquid"),
    "snippets/clx-pack-tcgallery.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-tcgallery.liquid"),
    "snippets/clx-pack-options.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-options.liquid"),
    "snippets/clx-pack-sizechart.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-sizechart.liquid"),
    "snippets/clx-pack-family.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-family.liquid"),
    "snippets/clx-pack-avail.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-avail.liquid"),
}
BOOT_TYPE = "clx-pack-boot"


def load_page(page_id):
    path = os.path.join(ROOT, "config", "pages", page_id + ".json")
    if not os.path.exists(path):
        raise SystemExit("no such page config: " + path)
    cfg = json.load(open(path, encoding="utf-8"))
    d = cfg.get("deploy")
    if not d:
        raise SystemExit(page_id + ".json has no `deploy` block - see straight-pack.json")
    for k in ("src_template", "dst_template", "handle", "features", "default_tier"):
        if not d.get(k):
            raise SystemExit("%s.json deploy.%s is missing" % (page_id, k))
    if d["src_template"] == d["dst_template"]:
        raise SystemExit("REFUSED: %s.json would write its own donor template" % page_id)
    d["call"] = ("{%% render 'clx-pack', pk_section_id: section.id, pk_handles: '%s', "
                 "pk_features: '%s', pk_default_tier: %d %%}" % (d["handle"], d["features"], int(d["default_tier"])))
    d.setdefault("boot_section_id", "clx_pack_boot")
    d.setdefault("fit_fix", None)
    return cfg, d


def fetch(gid, fn):
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:2){ nodes {
           body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    t = gql(q, {"id": gid, "n": [fn]})["theme"]
    n = t["files"]["nodes"]
    return t, (n[0]["body"]["content"] if n else None)


def build_template(src, dep):
    m = re.match(r"\s*/\*.*?\*/\s*", src, re.S)
    head, body = (src[:m.end()], src[m.end():]) if m else ("", src)
    data = json.loads(body)
    hits = 0
    for sec in data.get("sections", {}).values():
        for _bid, blk in (sec.get("blocks") or {}).items():
            liquid = (blk.get("settings") or {}).get("custom_liquid", "")
            if blk.get("type") == "custom_liquid" and re.search(r"render '(clx-qty-break|clx-pack)'", liquid):
                blk["settings"]["custom_liquid"] = dep["call"]
                hits += 1
    if hits != 1:
        raise SystemExit("expected exactly one quantity block in %s, found %d - aborting" % (dep["src_template"], hits))
    if dep.get("fit_fix"):
        wrong, right = dep["fit_fix"]
        for sec in data.get("sections", {}).values():
            for _bid, blk in (sec.get("blocks") or {}).items():
                liquid = (blk.get("settings") or {}).get("custom_liquid", "")
                if blk.get("type") == "custom_liquid" and wrong in liquid:
                    blk["settings"]["custom_liquid"] = liquid.replace(wrong, right)
    bid = dep["boot_section_id"]
    data["sections"][bid] = {"type": BOOT_TYPE, "settings": {"default_tier": str(int(dep["default_tier"]))}}
    data["order"] = [bid] + [s for s in data["order"] if s != bid]
    return head + json.dumps(data, indent=2, ensure_ascii=False)


def norm(s):
    return (s or "").replace("\r\n", "\n")


def arg(flag, default=None):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if len(sys.argv) > i + 1:
            return sys.argv[i + 1]
    return default


def check_family_targets(gid, dep):
    """The 'family' row links to sibling PRODUCTS. A product whose templateSuffix has no template on
    the TARGET theme falls back to the generic product.json, so the card advertises a pack page and
    lands the shopper on a bare PDP. That is silent - Shopify returns 200 - so refuse it here.

    This is exactly what happened on 2026-10-12: product.tc-pack-plus.json existed on dev only, and
    the live plus URL rendered the default template with no widget at all.
    """
    if "family" not in dep["features"]:
        return
    cfg_path = os.path.join(ROOT, "config", "family.json")
    if not os.path.exists(cfg_path):
        raise SystemExit("features list 'family' but config/family.json is missing")
    handles = [c["handle"] for c in json.load(open(cfg_path, encoding="utf-8")).get("cards", []) if c.get("handle")]
    q = """query($h:String!){ productByHandle(handle:$h){ handle status templateSuffix } }"""
    need, missing = {}, []
    for h in handles:
        p = gql(q, {"h": h})["productByHandle"]
        if not p:
            missing.append("%s -> no such product" % h)
            continue
        suffix = p.get("templateSuffix")
        if suffix:
            need.setdefault("templates/product.%s.json" % suffix, []).append(h)
    for fn, hs in need.items():
        _, body = fetch(gid, fn)
        if body is None:
            missing.append("%s -> %s is NOT on this theme (card would land on the generic PDP)"
                           % (", ".join(hs), fn))
    if missing:
        raise SystemExit("REFUSED: the 'family' row would link to a page this theme cannot render:\n  "
                         + "\n  ".join(missing)
                         + "\n\nDeploy that page's template to this theme first, or drop the card from"
                           " config/family.json. Do not ship a card that promises a pack page and"
                           " delivers a bare product page.")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme = sys.argv[1]
    page_id = arg("--page", "straight-pack")
    write, live_ok = "--write" in sys.argv, "--i-know-this-is-live" in sys.argv
    _cfg, dep = load_page(page_id)
    src_tpl, dst_tpl = dep["src_template"], dep["dst_template"]
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme
    meta, src = fetch(gid, src_tpl)
    print("page %s -> %s   (handle %s, tier %s, features %s)"
          % (page_id, dst_tpl, dep["handle"], dep["default_tier"], dep["features"]))
    print("theme %s  role=%s  name=%r" % (theme, meta["role"], meta["name"]))
    if meta["role"] == "MAIN" and not live_ok:
        raise SystemExit("REFUSED: published theme. Re-run with --i-know-this-is-live once the owner has said to ship.")
    if src is None:
        raise SystemExit(src_tpl + " not found")
    check_family_targets(gid, dep)
    tpl = build_template(src, dep)
    want = {fn: open(p, encoding="utf-8").read() for fn, p in LOCAL.items()}
    files = []
    # the section and snippets go first: the template names the boot section, so it must exist when the template lands
    for fn, body in want.items():
        _, cur = fetch(gid, fn)
        if norm(cur) != norm(body):
            files.append({"filename": fn, "body": {"type": "TEXT", "value": body}})
    _, cur_tpl = fetch(gid, dst_tpl)
    if cur_tpl != tpl:
        files.append({"filename": dst_tpl, "body": {"type": "TEXT", "value": tpl}})
    print("  would write:", [f["filename"] for f in files] or "nothing (already current)")
    print("  never writes:", src_tpl)
    if not write or not files:
        print("  DRY RUN" if not write else "  nothing to do")
        return
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){
           upsertedThemeFiles { filename } userErrors { filename message } } }"""
    code = [f for f in files if f["filename"] != dst_tpl]
    tail = [f for f in files if f["filename"] == dst_tpl]
    for batch in ([code] if code else []) + ([tail] if tail else []):
        r = gql(m, {"id": gid, "files": batch})["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
        print("  upserted:", [f["filename"] for f in r["upsertedThemeFiles"]])
    ok = True
    for fn, body in want.items():
        _, back = fetch(gid, fn)
        ok = ok and norm(back) == norm(body)
    _, back_t = fetch(gid, dst_tpl)
    _, back_src = fetch(gid, src_tpl)
    call = dep["call"]
    unescaped = (back_t or "").replace("\\u0027", "'").replace('\\"', '"')
    ok = ok and (call in unescaped or json.dumps(call)[1:-1] in (back_t or "")) \
        and BOOT_TYPE in (back_t or "") and back_src == src
    print("  read-back: snippets + boot section match, %s renders clx-pack with features, %s untouched = %s"
          % (dst_tpl, src_tpl, ok))
    if not ok:
        raise SystemExit("READ-BACK MISMATCH")


if __name__ == "__main__":
    main()
