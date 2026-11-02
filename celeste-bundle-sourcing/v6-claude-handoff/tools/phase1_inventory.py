"""Phase 1 - inspect and freeze the V3 source from Shopify Admin.

Records the real product fields, the REAL assigned template suffix, every variant and
media item, metafields, collections, tags and SEO, plus the live theme id and the
theme files the assigned template depends on. Writes build/source-inventory.json.

Read-only. No mutations anywhere in this file.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build"
EV = OUT / "evidence"
OUT.mkdir(exist_ok=True)
EV.mkdir(exist_ok=True)

V3_HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"

PRODUCT_Q = """
query($handle: String!){
  productByIdentifier(identifier: {handle: $handle}){
    id legacyResourceId title handle status templateSuffix
    descriptionHtml vendor productType tags createdAt updatedAt publishedAt
    hasOnlyDefaultVariant totalInventory tracksInventory
    options{ id name position optionValues{ id name } }
    seo{ title description }
    featuredMedia{ id ... on MediaImage{ image{ url width height altText } } }
    priceRangeV2{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } }
    resourcePublicationsCount{ count }
    resourcePublications(first: 20){
      nodes{ isPublished publishDate publication{ id name } }
    }
    collections(first: 50){ nodes{ id handle title } }
    metafields(first: 100){
      nodes{ id namespace key type value ownerType }
    }
    sellingPlanGroups(first: 10){ nodes{ id name appId } }
    media(first: 250){
      nodes{ id mediaContentType alt status
             ... on MediaImage{ image{ url width height } }
             ... on Video{ sources{ url format } } }
    }
  }
}
"""

VARIANTS_Q = """
query($id: ID!, $after: String){
  product(id: $id){
    variants(first: 100, after: $after){
      pageInfo{ hasNextPage endCursor }
      nodes{
        id legacyResourceId title sku price compareAtPrice position
        availableForSale inventoryQuantity inventoryPolicy taxable taxCode barcode
        selectedOptions{ name value }
        image{ url }
        media(first: 5){ nodes{ id } }
        inventoryItem{ id sku tracked requiresShipping measurement{ weight{ value unit } }
                       inventoryLevels(first: 10){ nodes{ id location{ id name } } } }
      }
    }
  }
}
"""


def main():
    print("shop:", sapi.SHOP, "api:", sapi.API_VERSION)

    live = sapi.live_theme()
    all_themes = sapi.themes()
    print(f"themes: {len(all_themes)}/{sapi.THEME_CAP}  live/MAIN={sapi.num(live['id'])} {live['name']!r}")

    d = sapi.gql(PRODUCT_Q, {"handle": V3_HANDLE})
    p = d["productByIdentifier"]
    if p is None:
        raise SystemExit(f"V3 product not found by handle {V3_HANDLE}")

    variants = []
    cursor = None
    while True:
        dv = sapi.gql(VARIANTS_Q, {"id": p["id"], "after": cursor})
        v = dv["product"]["variants"]
        variants.extend(v["nodes"])
        if not v["pageInfo"]["hasNextPage"]:
            break
        cursor = v["pageInfo"]["endCursor"]

    # Does a V6 product / template already exist? Resume rather than duplicate.
    existing = sapi.gql(
        """query{
             products(first: 20, query: "title:*V6* OR handle:*v6*"){
               nodes{ id legacyResourceId title handle status templateSuffix }
             }
           }"""
    )["products"]["nodes"]

    inv = {
        "captured_at_shop": sapi.SHOP,
        "api_version": sapi.API_VERSION,
        "live_theme": {"id": sapi.num(live["id"]), "name": live["name"], "role": live["role"]},
        "theme_count": len(all_themes),
        "theme_cap": sapi.THEME_CAP,
        "themes": [{"id": sapi.num(t["id"]), "name": t["name"], "role": t["role"]} for t in all_themes],
        "v3_product": p,
        "v3_variants": variants,
        "v3_variant_count": len(variants),
        "v3_media_count": len(p["media"]["nodes"]),
        "existing_v6_candidates": existing,
    }
    (OUT / "source-inventory.json").write_text(json.dumps(inv, indent=2), encoding="utf-8")

    print()
    print("V3 product id      :", p["legacyResourceId"], p["id"])
    print("V3 title           :", p["title"])
    print("V3 handle          :", p["handle"])
    print("V3 status          :", p["status"])
    print("V3 templateSuffix  :", repr(p["templateSuffix"]))
    print("V3 vendor/type     :", p["vendor"], "/", p["productType"])
    print("V3 tags            :", p["tags"])
    print("V3 options         :", [(o["name"], len(o["optionValues"])) for o in p["options"]])
    print("V3 variants        :", len(variants))
    print("V3 media           :", len(p["media"]["nodes"]))
    print("V3 price range     :", p["priceRangeV2"]["minVariantPrice"]["amount"], "-",
          p["priceRangeV2"]["maxVariantPrice"]["amount"])
    print("V3 collections     :", [c["handle"] for c in p["collections"]["nodes"]])
    print("V3 metafields      :", len(p["metafields"]["nodes"]))
    print("V3 selling plans   :", p["sellingPlanGroups"]["nodes"])
    print("V3 publications    :", [(n["publication"]["name"], n["isPublished"])
                                   for n in p["resourcePublications"]["nodes"]])
    print("existing V6-ish    :", [(x["handle"], x["status"], x["templateSuffix"]) for x in existing])
    print()
    print("wrote", OUT / "source-inventory.json")


if __name__ == "__main__":
    main()
