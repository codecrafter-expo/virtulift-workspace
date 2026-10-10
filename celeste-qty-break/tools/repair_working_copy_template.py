"""Isolate the existing UltraSculpt Working Copy's pack template and widget.

Dry-run by default. --write creates only two new theme files and assigns the
copy's template suffix. Never modifies the donor, shared files, or discounts.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "celeste-pdp-rebuild" / "tools"))
import shopify_api as api

api.API_VERSION = "2025-10"
ORIGINAL = "gid://shopify/Product/7999863226419"
COPY = "gid://shopify/Product/8007036370995"
THEME = "gid://shopify/OnlineStoreTheme/146022301747"
HANDLE = "ultrasculpt\u2122-high-rise-pocket-legging-packs-working-copy"
SOURCE_HANDLE = "ultrasculpt-high-rise-pocket-legging-packs"
SUFFIX = "tc-pack-working-copy"
PAIRS = {
    "snippets/clx-pack.liquid": "snippets/clx-pack-working-copy.liquid",
    "templates/product.tc-pack.json": "templates/product.tc-pack-working-copy.json",
}


def read():
    q = '''query($theme:ID!,$names:[String!]!,$original:ID!,$copy:ID!){
      theme(id:$theme){id role files(first:10,filenames:$names){nodes{filename
        body{... on OnlineStoreThemeFileBodyText{content}}}}}
      original:product(id:$original){id handle title status templateSuffix updatedAt}
      copy:product(id:$copy){id handle title status templateSuffix updatedAt}
    }'''
    return api.gql(q, {"theme": THEME, "names": list(PAIRS) + list(PAIRS.values()),
                       "original": ORIGINAL, "copy": COPY}, retries=1)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def main():
    before = read()
    assert before["copy"]["handle"] == HANDLE
    assert before["original"]["handle"] == SOURCE_HANDLE
    files = {n["filename"]: n["body"]["content"] for n in before["theme"]["files"]["nodes"]}
    desired = {}
    for source, target in PAIRS.items():
        assert files[source].count(SOURCE_HANDLE) == 1, source
        expected = files[source].replace(SOURCE_HANDLE, HANDLE)
        if target.endswith(".json"):
            assert expected.count("render 'clx-pack',") == 1
            expected = expected.replace("render 'clx-pack',", "render 'clx-pack-working-copy',")
        local = (ROOT / "theme" / target).read_text(encoding="utf-8")
        assert local.rstrip() == expected.rstrip(), "Live source changed; rebuild " + target
        assert target not in files or files[target].rstrip() == expected.rstrip(), "Refuse overwrite: " + target
        desired[target] = local
    print(json.dumps({"theme": THEME, "role": before["theme"]["role"],
                      "copy": before["copy"], "create": list(desired),
                      "assign_suffix": SUFFIX, "original_untouched": ORIGINAL}))
    if "--write" not in sys.argv:
        print("DRY RUN")
        return
    missing = [{"filename": name, "body": {"type": "TEXT", "value": body}}
               for name, body in desired.items() if name not in files]
    if missing:
        mutation = '''mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
          themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename}
            userErrors{filename message}}}'''
        result = api.gql(mutation, {"id": THEME, "files": missing}, retries=1)["themeFilesUpsert"]
        assert not result["userErrors"], result["userErrors"]
        print(json.dumps({"created": result["upsertedThemeFiles"]}))
    intermediate = read()
    saved = {n["filename"]: n["body"]["content"] for n in intermediate["theme"]["files"]["nodes"]}
    assert all(saved.get(k, "").rstrip() == v.rstrip() for k, v in desired.items())
    if intermediate["copy"]["templateSuffix"] != SUFFIX:
        mutation = '''mutation($product:ProductUpdateInput!){productUpdate(product:$product){
          product{id handle templateSuffix status} userErrors{field message}}}'''
        result = api.gql(mutation, {"product": {"id": COPY, "templateSuffix": SUFFIX}}, retries=1)["productUpdate"]
        assert not result["userErrors"], result["userErrors"]
        print(json.dumps({"assigned": result["product"]}))
    after = read()
    back = {n["filename"]: n["body"]["content"] for n in after["theme"]["files"]["nodes"]}
    assert before["original"] == after["original"], "Original product changed during run"
    assert all(back[k] == files[k] for k in PAIRS), "Original theme files changed during run"
    assert after["copy"]["templateSuffix"] == SUFFIX
    assert before["copy"]["status"] == after["copy"]["status"]
    print(json.dumps({"verified": True, "original_product_unchanged": True,
                      "original_files_sha256": {k: digest(back[k]) for k in PAIRS},
                      "copy_status_preserved": after["copy"]["status"]}))


if __name__ == "__main__":
    main()
