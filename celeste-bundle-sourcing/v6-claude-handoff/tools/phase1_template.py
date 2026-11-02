"""Phase 1 step 3 - pull the REAL assigned V3 template and map its dependencies.

Saves the template JSON plus a dependency map (section types -> section files, the
assets/snippets those sections reference) under build/source-theme/.
Read-only.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "source-theme"
OUT.mkdir(parents=True, exist_ok=True)

LIVE = "146022301747"
TEMPLATE = "templates/product.square-hero-v3.json"


def strip_json_comment(text):
    """Shopify JSON templates are prefixed with an auto-generated /* ... */ banner."""
    t = text.lstrip("﻿").lstrip()
    while t.startswith("/*"):
        end = t.find("*/")
        if end == -1:
            break
        t = t[end + 2:].lstrip()
    return t


def body_text(node):
    b = node.get("body") or {}
    if "content" in b:
        return b["content"]
    return None


def main():
    live = sapi.live_theme()
    assert sapi.num(live["id"]) == LIVE, f"live theme moved: {sapi.num(live['id'])}"
    print("live/MAIN theme:", LIVE, live["name"])

    got = sapi.theme_files(LIVE, [TEMPLATE])
    node = got[TEMPLATE]
    text = body_text(node)
    print(f"{TEMPLATE}: declared size={node['size']} fetched_len={len(text)}")
    if len(text) < int(node["size"]) * 0.98:
        raise SystemExit("template body looks truncated; re-read before trusting")
    (OUT / "product.square-hero-v3.json").write_text(text, encoding="utf-8")

    tpl = json.loads(strip_json_comment(text))
    order = tpl.get("order", [])
    sections = tpl.get("sections", {})
    print(f"template: {len(sections)} sections, order has {len(order)} entries")

    types = []
    for sid in order:
        s = sections.get(sid, {})
        types.append((sid, s.get("type"), len(s.get("blocks", {})) if isinstance(s.get("blocks"), dict) else 0))
    for sid, t, nb in types:
        print(f"  {sid:38} type={t:34} blocks={nb}")

    # Which section files exist for those types, and how big are they?
    all_files = sapi.list_theme_files(LIVE)
    size_by_name = {f["filename"]: int(f["size"]) for f in all_files}
    dep = {"template": TEMPLATE, "order": order, "sections": {}}
    for sid, t, nb in types:
        fn = f"sections/{t}.liquid"
        dep["sections"][sid] = {"type": t, "file": fn, "size": size_by_name.get(fn), "blocks": nb}

    # Read each distinct section file and extract its asset/snippet references.
    distinct = sorted({d["file"] for d in dep["sections"].values() if d["size"]})
    print(f"\ndistinct section files: {len(distinct)}")
    refs = {}
    bodies = sapi.theme_files(LIVE, distinct)
    for fn in distinct:
        n = bodies.get(fn)
        if not n:
            print("  MISSING", fn)
            continue
        txt = body_text(n) or ""
        truncated = len(txt) < int(n["size"]) * 0.98
        assets = sorted(set(re.findall(r"""['"]([A-Za-z0-9_\-.]+\.(?:css|js))['"]\s*\|\s*asset_url""", txt)))
        renders = sorted(set(re.findall(r"""\{%-?\s*(?:render|include)\s+['"]([^'"]+)['"]""", txt)))
        refs[fn] = {"size": int(n["size"]), "fetched": len(txt), "truncated": truncated,
                    "assets": assets, "snippets": renders}
        print(f"  {fn:46} size={int(n['size']):>7} fetched={len(txt):>7} trunc={truncated} "
              f"assets={len(assets)} snippets={len(renders)}")
        (OUT / fn.replace("/", "__")).write_text(txt, encoding="utf-8")

    dep["section_refs"] = refs
    dep["file_sizes_of_interest"] = {k: v for k, v in size_by_name.items()
                                     if k.startswith(("templates/product", "sections/clx", "snippets/clx"))}
    (OUT / "dependency-map.json").write_text(json.dumps(dep, indent=2), encoding="utf-8")
    print("\nwrote", OUT / "dependency-map.json")


if __name__ == "__main__":
    main()
