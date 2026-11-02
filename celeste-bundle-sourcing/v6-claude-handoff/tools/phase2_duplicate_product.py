"""Phase 2b - duplicate V3 into a DRAFT V6 product and build an old->new ID map.

Creates nothing if a V6 product already exists at the target handle; it resumes instead.
Never publishes to a sales channel, never touches V3, never activates supplier mappings.
"""
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build"
EV = OUT / "evidence"
EV.mkdir(parents=True, exist_ok=True)

V3_HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
V6_HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v6-0"
V6_TITLE = "UltraSculpt High-Waisted Tummy Control Leggings V6.0"
V6_SUFFIX = "square-hero-v6"   # source suffix is square-hero-v3; only the version token changes

VARIANTS_Q = """
query($id: ID!, $after: String){
  product(id: $id){
    id legacyResourceId title handle status templateSuffix
    options{ name position optionValues{ name } }
    variants(first: 100, after: $after){
      pageInfo{ hasNextPage endCursor }
      nodes{ id legacyResourceId title sku price availableForSale inventoryQuantity
             inventoryPolicy selectedOptions{ name value } image{ url } }
    }
  }
}
"""


def all_variants(pid):
    out, cur, head = [], None, None
    while True:
        d = sapi.gql(VARIANTS_Q, {"id": pid, "after": cur})
        p = d["product"]
        head = {k: p[k] for k in ("id", "legacyResourceId", "title", "handle", "status",
                                  "templateSuffix", "options")}
        out.extend(p["variants"]["nodes"])
        if not p["variants"]["pageInfo"]["hasNextPage"]:
            return head, out
        cur = p["variants"]["pageInfo"]["endCursor"]


def by_handle(h):
    return sapi.gql(
        """query($h: String!){ productByIdentifier(identifier:{handle:$h}){
             id legacyResourceId title handle status templateSuffix } }""",
        {"h": h})["productByIdentifier"]


def main():
    v3 = by_handle(V3_HANDLE)
    if not v3:
        raise SystemExit("V3 not found")
    print("V3:", v3["legacyResourceId"], v3["status"], v3["templateSuffix"])

    v6 = by_handle(V6_HANDLE)
    if v6:
        print("RESUME: V6 already exists ->", v6["legacyResourceId"], v6["status"])
    else:
        print("duplicating V3 -> V6 (status DRAFT)...")
        d = sapi.gql(
            """mutation($id: ID!, $title: String!){
                 productDuplicate(productId:$id, newTitle:$title, newStatus: DRAFT,
                                  includeImages: true, includeTranslations: true){
                   newProduct{ id legacyResourceId title handle status templateSuffix }
                   imageJob{ id done }
                   userErrors{ field message }
                 }
               }""",
            {"id": v3["id"], "title": V6_TITLE},
        )
        res = d["productDuplicate"]
        if res["userErrors"]:
            raise SystemExit("productDuplicate userErrors: " + json.dumps(res["userErrors"]))
        if not res["newProduct"]:
            raise SystemExit("productDuplicate returned no product: " + json.dumps(res))
        v6 = res["newProduct"]
        print("created:", v6["legacyResourceId"], v6["handle"], v6["status"])
        if res.get("imageJob"):
            print("image job:", res["imageJob"])
            for _ in range(60):
                job = sapi.gql("query($id: ID!){ job(id:$id){ id done } }",
                               {"id": res["imageJob"]["id"]})["job"]
                if job and job["done"]:
                    break
                time.sleep(5)
            print("image job done:", job)

    # Force the exact handle and the V6 template suffix.
    need = {}
    if v6["handle"] != V6_HANDLE:
        need["handle"] = V6_HANDLE
    if v6["templateSuffix"] != V6_SUFFIX:
        need["templateSuffix"] = V6_SUFFIX
    if v6["status"] != "DRAFT":
        need["status"] = "DRAFT"
    if need:
        print("productUpdate:", need)
        d = sapi.gql(
            """mutation($in: ProductUpdateInput!){
                 productUpdate(product:$in){
                   product{ id legacyResourceId handle status templateSuffix }
                   userErrors{ field message }
                 }
               }""",
            {"in": dict(id=v6["id"], **need)},
        )
        if d["productUpdate"]["userErrors"]:
            raise SystemExit(json.dumps(d["productUpdate"]["userErrors"]))
        v6 = d["productUpdate"]["product"]
        print("now:", v6["handle"], v6["status"], v6["templateSuffix"])

    # Build the old -> new variant map keyed by the real option triple.
    v3h, v3v = all_variants(v3["id"])
    v6h, v6v = all_variants(v6["id"])
    print(f"variants: V3={len(v3v)}  V6={len(v6v)}")

    def key(v):
        return tuple(sorted((o["name"], o["value"]) for o in v["selectedOptions"]))

    v3_by_key = {key(v): v for v in v3v}
    v6_by_key = {key(v): v for v in v6v}
    missing = sorted(set(v3_by_key) - set(v6_by_key))
    extra = sorted(set(v6_by_key) - set(v3_by_key))
    vmap = []
    for k, a in v3_by_key.items():
        b = v6_by_key.get(k)
        vmap.append({
            "options": dict(k),
            "v3_variant_id": a["legacyResourceId"], "v6_variant_id": b["legacyResourceId"] if b else None,
            "v3_sku": a["sku"], "v6_sku": b["sku"] if b else None,
            "v3_price": a["price"], "v6_price": b["price"] if b else None,
            "v6_available": b["availableForSale"] if b else None,
            "v6_inventory": b["inventoryQuantity"] if b else None,
            "v6_inventory_policy": b["inventoryPolicy"] if b else None,
        })

    # Media count check (duplicate copies media asynchronously).
    counts = sapi.gql(
        """query($a: ID!, $b: ID!){
             a: product(id:$a){ media(first:250){ nodes{ id } } metafields(first:100){ nodes{ id } } }
             b: product(id:$b){ media(first:250){ nodes{ id } } metafields(first:100){ nodes{ id } } }
           }""",
        {"a": v3["id"], "b": v6["id"]},
    )
    media_v3 = len(counts["a"]["media"]["nodes"])
    media_v6 = len(counts["b"]["media"]["nodes"])
    mf_v3 = len(counts["a"]["metafields"]["nodes"])
    mf_v6 = len(counts["b"]["metafields"]["nodes"])
    print(f"media: V3={media_v3} V6={media_v6} | metafields: V3={mf_v3} V6={mf_v6}")

    # V3 must be untouched.
    v3_after = by_handle(V3_HANDLE)
    unchanged = (v3_after["legacyResourceId"] == v3["legacyResourceId"]
                 and v3_after["status"] == v3["status"]
                 and v3_after["templateSuffix"] == v3["templateSuffix"]
                 and v3_after["handle"] == v3["handle"])
    print("V3 unchanged:", unchanged)

    out = {
        "v3": v3, "v6": v6,
        "v3_variant_count": len(v3v), "v6_variant_count": len(v6v),
        "variants_missing_in_v6": [dict(k) for k in missing],
        "variants_extra_in_v6": [dict(k) for k in extra],
        "media_v3": media_v3, "media_v6": media_v6,
        "metafields_v3": mf_v3, "metafields_v6": mf_v6,
        "v3_unchanged": unchanged,
        "variant_map": vmap,
    }
    (OUT / "v6-product-map.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", OUT / "v6-product-map.json")


if __name__ == "__main__":
    main()
