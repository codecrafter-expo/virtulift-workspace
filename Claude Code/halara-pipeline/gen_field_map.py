"""Generate config/field-map.yaml from the live source-template.xlsx headers.

Reads the byte-exact 358 column headers from the Products sheet and assigns
every column one of three classes (per plan sections 4.1-4.3):

  override-core      core product / variant / image columns rebuilt per clone
  override-value     value metafields filled from scraped Halara data
  inherit-reference  reference metafields + passthrough columns kept from source

A `subclass` disambiguates the inherit bucket (reference-metafield vs
inherit-passthrough) and flags cleared id columns, without adding a 4th class.

Run:  python gen_field_map.py
Output is editable; re-run only to regenerate from a new template.
"""
import openpyxl
import halara_common as hc

# --- override-core: exact column names (plan 4.1 + duplication mechanics) ----
CORE = {
    "ID": "clear",
    "Variant ID": "clear",
    "Variant Inventory Item ID": "clear",
    "Row #": "clear",
    "Top Row": "clear",
    "Handle": "generated",
    "Command": "generated",
    "Title": "generated",
    "Body HTML": "generated",
    "Vendor": "generated",
    "Type": "generated",
    "Tags": "generated",
    "Tags Command": "generated",
    "Status": "generated",
    "Published": "generated",
    "Image Type": "generated",
    "Image Src": "generated",
    "Image Command": "generated",
    "Image Position": "generated",
    "Image Width": "generated",
    "Image Height": "generated",
    "Image Alt Text": "generated",
    "Variant Command": "generated",
    "Option1 Name": "generated",
    "Option1 Value": "generated",
    "Option2 Name": "generated",
    "Option2 Value": "generated",
    "Option3 Name": "generated",
    "Option3 Value": "generated",
    "Variant Position": "generated",
    "Variant SKU": "generated",
    "Variant Image": "generated",
    "Variant Price": "generated",
    "Variant Compare At Price": "generated",
}

CORE_SRC = {
    "Handle": ("generated: handle_prefix + '-' + slug", "handle",
               "New unique handle for the clone"),
    "Command": ("constant: NEW", "", "Creates the clone product"),
    "Title": ("reqGoodsBasicInfo.title", "title",
              "Per pairing.title_mode (scraped|source|template:<pattern>)"),
    "Body HTML": ("reqGoodsBasicInfo.description / sellingPoints", "body_html",
                  "Sanitized scraped description; falls back to source if empty"),
    "Vendor": ("pairing.vendor / brand", "vendor", "Brand vendor name"),
    "Type": ("constant: Leggings", "", "Source had it blank"),
    "Tags": ("derived: badge:<badge>, promo:<promo> + category", "tags",
             "Theme reads badge: and promo: prefixes"),
    "Tags Command": ("constant: REPLACE", "", "Replace tags on the clone"),
    "Status": ("constant: Active", "", ""),
    "Published": ("constant: True", "", ""),
    "Image Src": ("variant-images.json[slug][color] (ordered)", "images",
                  "One row per image; positions 1..N"),
    "Image Command": ("constant: MERGE", "", ""),
    "Image Position": ("derived: 1..N", "", ""),
    "Image Alt Text": ("derived: '<title> - <color>'", "",
                       "Helps color->image matching in the theme"),
    "Option1 Name": ("constant: Color", "", ""),
    "Option1 Value": ("reqGoodsBasicInfo.colors[].label", "colors", ""),
    "Option2 Name": ("constant: Size", "", ""),
    "Option2 Value": ("reqGoodsBasicInfo sizes", "sizes", ""),
    "Variant SKU": ("generated from skcId / handle+color+size", "", ""),
    "Variant Image": ("first image of that color", "",
                      "Links variant -> image"),
    "Variant Price": ("reqGoodsBasicInfo salePrice", "price", ""),
    "Variant Compare At Price": ("reqGoodsBasicInfo marketPrice", "compare_at_price", ""),
}

# --- override-value: value metafields (plan 4.2) -----------------------------
# header -> (next_data_path, record_key, notes)
VALUE = {
    "Metafield: custom.pdp_brand_name [single_line_text_field]":
        ("pairing.brand", "brand_name", "Brand string"),
    "Metafield: custom.pdp_title_override [single_line_text_field]":
        ("reqGoodsBasicInfo.title", "title", "Full scraped title"),
    "Metafield: custom.pdp_rating [number_decimal]":
        ("reviews JSON-LD AggregateRating.ratingValue", "reviews.aggregate.rating",
         "Reviews aggregate rating"),
    "Metafield: custom.pdp_review_count [number_integer]":
        ("reviews JSON-LD AggregateRating.reviewCount", "reviews.aggregate.count",
         "Reviews aggregate count"),
    "Metafield: custom.pdp_reviews_link [url]":
        ("constant: #reviews", "", "Anchor / app link"),
    "Metafield: custom.pdp_promo_text [single_line_text_field]":
        ("reqGoodsBasicInfo.promotionInfo.text", "promo_text", "Scraped promo string"),
    "Metafield: descriptors.short_description [multi_line_text_field]":
        ("reqGoodsBasicInfo.sellingPoint", "short_description", "Short benefit blurb"),
    "Metafield: custom.pdp_fabric_title [single_line_text_field]":
        ("reqGoodsBasicInfo.fabric.title", "fabric_title", "Fabric section heading"),
    "Metafield: custom.pdp_fabric_description [multi_line_text_field]":
        ("reqGoodsBasicInfo.fabric.description", "fabric_description",
         "Fabric / technology copy"),
    "Metafield: custom.pdp_community_title [single_line_text_field]":
        ("reqGoodsBasicInfo.community.title", "community_title", "Community heading"),
    "Metafield: custom.pdp_community_points [list.single_line_text_field]":
        ("reqGoodsBasicInfo.community.points", "community_points",
         "JSON array of points"),
    "Metafield: custom.pdp_designed_for_title [single_line_text_field]":
        ("constant: Designed for", "designed_for_title", ""),
    "Metafield: custom.pdp_designed_for_items [list.single_line_text_field]":
        ("reqGoodsBasicInfo.designedFor", "designed_for_items",
         "JSON array of use-cases"),
    "Metafield: custom.pdp_enable_size_chart [boolean]":
        ("derived: True if size chart scraped", "size_chart.enabled", ""),
    "Metafield: custom.pdp_size_chart_title [single_line_text_field]":
        ("constant: Size Chart", "size_chart.title", ""),
    "Metafield: custom.pdp_size_chart_body_measurements [json]":
        ("reqGoodsBasicInfo.sizeInfo.bodyTable", "size_chart.body_measurements",
         "Scraped body table -> JSON"),
    "Metafield: custom.pdp_size_chart_product_measurements [json]":
        ("reqGoodsBasicInfo.sizeInfo.productTable", "size_chart.product_measurements",
         "Scraped garment table -> JSON"),
    "Metafield: custom.pdp_size_chart_note [multi_line_text_field]":
        ("reqGoodsBasicInfo.sizeInfo.note", "size_chart.note", "Chart note"),
    "Metafield: custom.pdp_size_chart_data [json]":
        ("derived: full structured chart object", "size_chart.data", ""),
    "Metafield: air_reviews_product.data [json]":
        ("reviews full payload", "reviews.payload", "Full reviews payload"),
    "Metafield: reviews.rating [rating]":
        ("reviews aggregate", "reviews.rating_object",
         "{scale_min,scale_max,value} object"),
    "Metafield: reviews.rating_count [number_integer]":
        ("reviews aggregate count", "reviews.aggregate.count", ""),
    "Metafield: air_reviews_product.review_avg [single_line_text_field]":
        ("reviews aggregate", "reviews.aggregate.rating", ""),
    "Metafield: air_reviews_product.review_count [number_integer]":
        ("reviews aggregate count", "reviews.aggregate.count", ""),
    "Metafield: custom.promo_text [single_line_text_field]":
        ("reqGoodsBasicInfo.promotionInfo.text", "promo_text", "Collection-card copy"),
    "Metafield: custom.promo_text_short [list.single_line_text_field]":
        ("derived from promo", "promo_text_short", ""),
    "Metafield: custom.collection_benefit [single_line_text_field]":
        ("collection card", "collection_benefit", ""),
    "Metafield: custom.collection_badge [single_line_text_field]":
        ("collection card / badge", "collection_badge", ""),
    "Metafield: custom.collection_promo_text [single_line_text_field]":
        ("collection card", "collection_promo_text", ""),
    "Metafield: custom.fit_features [single_line_text_field]":
        ("reqGoodsBasicInfo.fitFeatures", "fit_features", ""),
}

REF_TOKENS = ("_reference]", "metaobject_reference", "product_reference",
              "collection_reference", "file_reference", "page_reference")


def classify(header):
    if header in CORE:
        sub = CORE[header]
        nd, rk, note = CORE_SRC.get(header, ("", "", ""))
        if sub == "clear":
            note = note or "Cleared so Shopify creates new records"
        return "override-core", sub, nd, rk, note
    if header in VALUE:
        nd, rk, note = VALUE[header]
        return "override-value", "value-metafield", nd, rk, note
    # reference metafields -> inherit unchanged (plan 4.3)
    if header.startswith("Metafield") and any(t in header for t in REF_TOKENS):
        return ("inherit-reference", "reference-metafield", "",
                "source (unchanged)", "Points at in-store objects; Phase 2 to swap")
    # everything else (inventory, seo, google-shopping, structural variant
    # fields, judgeme, etc.) is copied verbatim from the source row.
    return ("inherit-reference", "inherit-passthrough", "",
            "source (unchanged)", "")


def yq(s):
    """Quote a scalar as a double-quoted YAML string (or null)."""
    if s is None or s == "":
        return '""'
    s = str(s).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{s}"'


def main():
    wb = openpyxl.load_workbook(hc.SOURCE_TEMPLATE, read_only=True)
    ws = wb["Products"]
    headers = list(next(ws.iter_rows(min_row=1, max_row=1, values_only=True)))
    wb.close()

    counts = {"override-core": 0, "override-value": 0, "inherit-reference": 0}
    lines = []
    lines.append("# field-map.yaml  --  generated by gen_field_map.py")
    lines.append("# Maps every Matrixify column to a fill class + Halara __NEXT_DATA__ source path.")
    lines.append("# Column names are byte-exact from config/source-template.xlsx (do not rename).")
    lines.append("# Classes:")
    lines.append("#   override-core      rebuilt per clone (title/vendor/tags/body/images/variants)")
    lines.append("#   override-value     value metafields filled from scraped data (kept from source if scrape empty)")
    lines.append("#   inherit-reference  reference metafields + passthrough columns copied from source unchanged")
    lines.append("version: 1")
    lines.append("source_template: \"config/source-template.xlsx\"")
    lines.append("column_count: %d" % len(headers))
    lines.append("classes:")
    lines.append('  override-core: "Rebuilt per clone from scraped data + constants"')
    lines.append('  override-value: "Value metafields filled from scraped Halara data"')
    lines.append('  inherit-reference: "Reference metafields and other columns copied from source unchanged"')
    lines.append("columns:")
    for h in headers:
        cls, sub, nd, rk, note = classify(h)
        counts[cls] += 1
        lines.append("  - name: %s" % yq(h))
        lines.append("    class: %s" % yq(cls))
        lines.append("    subclass: %s" % yq(sub))
        lines.append("    next_data_path: %s" % yq(nd))
        lines.append("    record_key: %s" % yq(rk))
        lines.append("    notes: %s" % yq(note))

    hc.FIELD_MAP.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote %s" % hc.FIELD_MAP)
    print("Columns: %d total -> %s" % (len(headers), counts))


if __name__ == "__main__":
    main()
