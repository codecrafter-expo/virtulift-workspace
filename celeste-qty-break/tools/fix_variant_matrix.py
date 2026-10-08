# -*- coding: utf-8 -*-
"""Rebuild custom.pdp_variant_matrix for ONE product, by id.

WHY THIS EXISTS. bsc_matrix.py scopes itself to `handle:hl-*`, so a product that
was duplicated OUT of that family inherits the source product's matrix metafield
and is then never corrected by any run. That is exactly what happened to
7990595289139 (ultrasculpt-everyday-legging-b2g1f-49-95): it carried 270 rows
whose variant ids all belong to 7988997029939 (hl-everyday-leggings-...),
overlap with its own variants = 0 of 270. The PDP merges that metafield to see
past Liquid's 250-variant cap, so the switcher could bind another product's
$34.95 variant to Add to Bag.

Encoding is bsc_matrix.build(), imported rather than reimplemented, so the
payload stays byte-compatible with the 7 products that are already correct.

Usage (run from anywhere):
  python fix_variant_matrix.py <PRODUCT_ID> [--write]
"""
import os, sys, json, argparse

PIPE = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline"
sys.path.insert(0, PIPE)
os.chdir(PIPE)                      # halara_common resolves .env relative to cwd
import bsc_matrix as BM             # noqa: E402

MSET = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
  metafields{ key namespace } userErrors{ field message } } }"""
MAX_BYTES = 64_000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("product_id")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    pid = f"gid://shopify/Product/{a.product_id}"
    sp = BM.sp_client()

    handle, total, payload = BM.build(sp, pid)
    new_ids = {r[0] for r in payload["v"]}
    print(f"product {a.product_id}  handle={handle}  variants={total}  rows={len(payload['v'])}")
    print(f"  options: {payload['n']}  dict sizes: {[len(d) for d in payload['o']]}")

    # sanity: the matrix must describe THIS product
    assert len(new_ids) == len(payload["v"]), "duplicate variant ids in payload"
    assert len(payload["v"]) == total, f"row count {len(payload['v'])} != variantsCount {total}"

    cur = sp.call("""query($id:ID!){ product(id:$id){
            metafield(namespace:"custom",key:"pdp_variant_matrix"){ value } } }""",
                  {"id": pid})["product"]["metafield"]
    if cur:
        old_ids = {r[0] for r in json.loads(cur["value"]).get("v", [])}
        print(f"  existing matrix rows={len(old_ids)}  overlap with real variants="
              f"{len(old_ids & new_ids)} ({100.0*len(old_ids & new_ids)/max(1,len(old_ids)):.0f}%)")
    else:
        print("  no existing matrix")

    blob = json.dumps(payload, separators=(",", ":"))
    print(f"  new payload: {len(blob):,} B (cap {MAX_BYTES:,})")
    if len(blob) > MAX_BYTES:
        sys.exit("payload exceeds the 64 KB metafield cap")

    if not a.write:
        print("\nDRY RUN — nothing written. Re-run with --write.")
        return

    r = sp.call(MSET, {"m": [{"ownerId": pid, "namespace": "custom",
                              "key": "pdp_variant_matrix", "type": "json", "value": blob}]})
    errs = r["metafieldsSet"]["userErrors"]
    if errs:
        sys.exit("userErrors: " + json.dumps(errs, indent=1))

    back = json.loads(sp.call("""query($id:ID!){ product(id:$id){
            metafield(namespace:"custom",key:"pdp_variant_matrix"){ value } } }""",
                              {"id": pid})["product"]["metafield"]["value"])
    back_ids = {r[0] for r in back["v"]}
    ov = len(back_ids & new_ids)
    print(f"written. read-back rows={len(back_ids)} overlap={ov} "
          f"({100.0*ov/max(1,len(back_ids)):.0f}%)")
    if ov != len(new_ids):
        sys.exit("read-back mismatch")
    print("OK")


if __name__ == "__main__":
    main()
