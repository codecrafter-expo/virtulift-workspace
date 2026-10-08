"""Upload the scraped Gymshark women's leggings (169 products) to celestelamour.com as a private DEMO.

Everything is created as DRAFT, tagged `gymshark-demo`, kept off every sales channel, and can be removed with --delete-demo.

  python upload_gymshark_demo.py                                   # DRY RUN: build + size-check every payload, no writes
  python upload_gymshark_demo.py --apply --confirm celestelamour.com --limit 1      # one product end to end
  python upload_gymshark_demo.py --apply --confirm celestelamour.com               # everything (resumable)
  python upload_gymshark_demo.py --apply --confirm celestelamour.com --stage reviews  # one stage
  python upload_gymshark_demo.py --verify                          # read-only checks against the store
  python upload_gymshark_demo.py --delete-demo --confirm celestelamour.com         # remove all demo data (asks to type a phrase)

Stages (in order): definitions, colours, products, collections, reviews, siblings, verify.
Credentials: env SHOPIFY_SHOP + SHOPIFY_ADMIN_TOKEN, or --env-file (default ../../Claude Code/halara-pipeline/.env). Never printed.
"""
import argparse
import csv
import datetime as dt
import html
import json
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from gsutil import load_json  # noqa: E402

STORE = "celestelamour.com"
API_VERSION = "2026-07"
DEFAULT_ENV = os.path.normpath(os.path.join(ROOT, "..", "Claude Code", "halara-pipeline", ".env"))
TAG = "gymshark-demo"
NS = "gymshark"
REVIEW_TYPE = "gymshark_review"
LEGGINGS_CATEGORY = "gid://shopify/TaxonomyCategory/aa-1-1-1-2"
COLLECTION_PREFIX = "gymshark-demo-"
STATE_PATH = os.path.join(HERE, "state", "state.json")
SIZE_LABELS = {"xxs": "XXS", "xs": "XS", "s": "S", "m": "M", "l": "L", "xl": "XL", "xxl": "XXL", "3xl": "3XL",
               "extra extra extra extra large": "4XL", "one size": "One Size", "default title": "Default Title"}
SIZE_ORDER = ["xxs", "xs", "s", "m", "l", "xl", "xxl", "3xl", "extra extra extra extra large", "one size", "default title"]
COLOR_LABEL = {"black": "Black", "blue": "Blue", "brown": "Brown", "green": "Green", "grey": "Grey", "multi": "Multi", "orange": "Orange",
               "pink": "Pink", "purple": "Purple", "red": "Red", "white": "White", "yellow": "Yellow", "teal": "Teal", "cream": "Cream"}
COLOR_BASE = {"Black": "Black", "Blue": "Blue", "Brown": "Brown", "Green": "Green", "Grey": "Gray", "Multi": "Multicolor", "Orange": "Orange",
              "Pink": "Pink", "Purple": "Purple", "Red": "Red", "White": "White", "Yellow": "Yellow", "Teal": "Blue", "Cream": "Beige"}
COLOR_HEX = {"Black": "#000000", "Blue": "#005BD3", "Brown": "#9A5630", "Green": "#05AA3D", "Grey": "#808080", "Multi": "#C8C8C8",
             "Orange": "#F57C00", "Pink": "#FFC0CB", "Purple": "#A54DCF", "Red": "#F61F1F", "White": "#FFFFFF", "Yellow": "#FBC02D",
             "Teal": "#008080", "Cream": "#F3E5C8"}
JSON_LIMIT = 120_000      # Shopify json metafield limit is 128 KB
TEXT_LIMIT = 64_000
LIST_LIMIT = 128
REF_LIST_LIMIT = 1024

# ------------------------------------------------------------------ product metafield definitions (namespace gymshark)
PRODUCT_FIELDS = [
    ("source_url", "url", "Gymshark URL"), ("source_product_id", "single_line_text_field", "Gymshark product ID"),
    ("style_sku", "single_line_text_field", "Style SKU"), ("colour_sku", "single_line_text_field", "Colour SKU"),
    ("colour_name", "single_line_text_field", "Colour name"), ("canonical_colour", "single_line_text_field", "Colour family"),
    ("category", "single_line_text_field", "Category"), ("subcategory", "single_line_text_field", "Subcategory"),
    ("division", "single_line_text_field", "Division"), ("segmentation", "single_line_text_field", "Segmentation"),
    ("range", "single_line_text_field", "Range / collection"), ("season", "single_line_text_field", "Season"),
    ("tier", "number_integer", "Tier"), ("gender", "single_line_text_field", "Gender"), ("fit", "single_line_text_field", "Fit"),
    ("garment_rise", "single_line_text_field", "Rise"), ("garment_length", "single_line_text_field", "Length"),
    ("seam_type", "single_line_text_field", "Seam type"), ("pattern_type", "single_line_text_field", "Pattern"),
    ("size_guide_name", "single_line_text_field", "Size guide name"), ("features", "list.single_line_text_field", "Features"),
    ("activities", "list.single_line_text_field", "Activities"), ("labels", "list.single_line_text_field", "Labels"),
    ("promotional_messaging", "single_line_text_field", "Promotional messaging"), ("is_new_release", "boolean", "New release"),
    ("will_restock", "boolean", "Will restock"), ("in_stock", "boolean", "In stock"), ("lowest_price", "number_decimal", "Lowest price (30 days)"),
    ("discount_percentage", "number_integer", "Discount %"), ("popularity", "number_integer", "Popularity index"),
    ("percent_in_stock", "number_integer", "% sizes in stock"), ("created_at", "date_time", "Gymshark created"),
    ("published_at", "date_time", "Gymshark published"), ("updated_at", "date_time", "Gymshark updated"),
    ("star_rating", "number_decimal", "Star rating"), ("rating_count", "number_integer", "Rating count"),
    ("reviews_en_count", "number_integer", "English reviews (style)"), ("review_summary", "json", "Review summary"),
    ("collection_position", "number_integer", "Collection position"), ("collection_view", "single_line_text_field", "Collection view"),
    ("sort_positions", "json", "Sort positions"), ("description_sections", "json", "Description sections"),
    ("size_and_fit", "multi_line_text_field", "Size & fit"), ("materials_and_care", "multi_line_text_field", "Materials & care"),
    ("material_composition", "multi_line_text_field", "Material composition"), ("model_info", "multi_line_text_field", "Model info"),
    ("content_blocks", "json", "Content blocks"), ("fabric_attributes", "json", "Fabric attributes"), ("size_guide", "json", "Size guide"),
    ("get_the_look", "json", "Get the look"), ("colour_swatches", "json", "Colour picker"),
    ("gymshark_collections", "list.single_line_text_field", "Gymshark collections"),
    ("gendered_collections", "list.single_line_text_field", "Gymshark gendered collections"),
    ("product_type_collections", "list.single_line_text_field", "Product Type collections"),
    ("title_es", "single_line_text_field", "Title (Spanish)"), ("description_es", "multi_line_text_field", "Description (Spanish)"),
]
REF_FIELDS = [("reviews", "list.metaobject_reference", "Reviews"), ("reviews_more", "list.metaobject_reference", "Reviews (continued)"),
              ("colour_siblings", "list.product_reference", "Colour siblings")]
FILTER_FIELDS = [("filter_product_type", "list.single_line_text_field", "Product Type"), ("filter_features", "list.single_line_text_field", "Features"),
                 ("filter_fit", "single_line_text_field", "Fit"), ("filter_rise", "single_line_text_field", "Rise"),
                 ("filter_activity", "list.single_line_text_field", "Activity"), ("filter_collection", "single_line_text_field", "Collection"),
                 ("filter_discount", "single_line_text_field", "Discount"), ("filter_price", "list.single_line_text_field", "Price")]
REVIEW_FIELDS = [
    ("summary", "single_line_text_field", "Summary", True), ("review_id", "single_line_text_field", "Review ID", True),
    ("rating", "number_integer", "Rating", True), ("title", "single_line_text_field", "Title", False),
    ("body", "multi_line_text_field", "Review", False), ("author", "single_line_text_field", "Author", False),
    ("location", "single_line_text_field", "Location", False), ("submitted_at", "date_time", "Submitted", False),
    ("recommends", "single_line_text_field", "Recommends", False), ("product", "product_reference", "Product", False),
    ("assignment", "single_line_text_field", "Linked by", False), ("reviewed_colour_sku", "single_line_text_field", "Reviewed colour SKU", False),
    ("reviewed_product_name", "single_line_text_field", "Reviewed product", False), ("reviewed_product_url", "url", "Reviewed product URL", False),
    ("style_sku", "single_line_text_field", "Style SKU", False), ("sub_ratings", "json", "Sub-ratings", False),
    ("reviewer_profile", "json", "Reviewer profile", False), ("photos", "list.url", "Photos", False),
    ("gymshark_reply", "multi_line_text_field", "Gymshark reply", False), ("gymshark_reply_date", "date_time", "Reply date", False),
    ("helpful_yes", "number_integer", "Helpful (yes)", False), ("helpful_no", "number_integer", "Helpful (no)", False),
    ("language", "single_line_text_field", "Language", False), ("source", "single_line_text_field", "Source", False),
]

Q_SHOP = "query { shop { myshopifyDomain primaryDomain { host } } locations(first: 20) { nodes { id name isActive fulfillsOnlineOrders } } publications(first: 50) { nodes { id name } } }"
Q_PRODUCT = """query($handle: String!) { productByIdentifier(identifier: { handle: $handle }) { id handle tags status } }"""
Q_MO_DEF = """query($type: String!) { metaobjectDefinitionByType(type: $type) { id type } }"""
Q_MF_DEFS = """query($ns: String!, $cursor: String) { metafieldDefinitions(first: 250, ownerType: PRODUCT, namespace: $ns, after: $cursor) {
  nodes { id key type { name } } pageInfo { hasNextPage endCursor } } }"""
Q_PUBS = """query($id: ID!) { node(id: $id) { ... on Publishable { resourcePublicationsV2(first: 50) { nodes { isPublished publication { id name } } } } } }"""
Q_COLLECTION = """query($handle: String!) { collectionByIdentifier(identifier: { handle: $handle }) { id handle productsCount { count } } }"""
M_MO_DEF = """mutation($definition: MetaobjectDefinitionCreateInput!) { metaobjectDefinitionCreate(definition: $definition) {
  metaobjectDefinition { id type } userErrors { field message code } } }"""
M_MF_DEF = """mutation($definition: MetafieldDefinitionInput!) { metafieldDefinitionCreate(definition: $definition) {
  createdDefinition { id key } userErrors { field message code } } }"""
M_UPSERT_MO = """mutation($handle: MetaobjectHandleInput!, $metaobject: MetaobjectUpsertInput!) { metaobjectUpsert(handle: $handle, metaobject: $metaobject) {
  metaobject { id handle } userErrors { field message code } } }"""
M_PRODUCT_SET = """mutation($input: ProductSetInput!, $identifier: ProductSetIdentifiers) { productSet(input: $input, identifier: $identifier, synchronous: true) {
  product { id handle status variantsCount { count } mediaCount { count } } userErrors { field message code } } }"""
M_UNPUBLISH = """mutation($id: ID!, $input: [PublicationInput!]!) { publishableUnpublish(id: $id, input: $input) { userErrors { field message } } }"""
M_COLLECTION_CREATE = """mutation($input: CollectionInput!) { collectionCreate(input: $input) { collection { id handle } userErrors { field message } } }"""
M_COLLECTION_ADD = """mutation($id: ID!, $productIds: [ID!]!) { collectionAddProducts(id: $id, productIds: $productIds) { collection { id } userErrors { field message } } }"""
M_COLLECTION_REORDER = """mutation($id: ID!, $moves: [MoveInput!]!) { collectionReorderProducts(id: $id, moves: $moves) { job { id } userErrors { field message } } }"""
M_METAFIELDS_SET = """mutation($metafields: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $metafields) { metafields { key } userErrors { field message code } } }"""
M_PRODUCT_DELETE = """mutation($input: ProductDeleteInput!) { productDelete(input: $input) { deletedProductId userErrors { field message } } }"""
M_COLLECTION_DELETE = """mutation($input: CollectionDeleteInput!) { collectionDelete(input: $input) { deletedCollectionId userErrors { field message } } }"""
M_MO_DELETE = """mutation($id: ID!) { metaobjectDelete(id: $id) { deletedId userErrors { field message } } }"""


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def clean(v):
    if v is None:
        return None
    s = html.unescape(str(v))
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", s)
    return s.strip()


def one_line(v, limit=250):
    s = clean(v)
    return re.sub(r"\s+", " ", s)[:limit] if s else None


def iso(v):
    """Shopify date_time metafields: 'YYYY-MM-DDTHH:MM:SS' (UTC)."""
    if v in (None, ""):
        return None
    try:
        if isinstance(v, (int, float)):
            d = dt.datetime.fromtimestamp(v / 1000, dt.timezone.utc)
        else:
            d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
            d = d.astimezone(dt.timezone.utc) if d.tzinfo else d
        return d.strftime("%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None


def load_env(path):
    shop, token = os.environ.get("SHOPIFY_SHOP"), os.environ.get("SHOPIFY_ADMIN_TOKEN")
    if (not shop or not token) and path and os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"\s*(SHOPIFY_SHOP|SHOPIFY_ADMIN_TOKEN)\s*=\s*(.+?)\s*$", line)
            if m:
                val = m.group(2).strip().strip('"').strip("'")
                shop = shop or val if m.group(1) == "SHOPIFY_SHOP" else shop
                token = token or val if m.group(1) == "SHOPIFY_ADMIN_TOKEN" else token
    if not shop or not token:
        sys.exit("Missing SHOPIFY_SHOP / SHOPIFY_ADMIN_TOKEN.")
    return shop, token


class Admin:
    def __init__(self, shop, token):
        host = shop if shop.endswith(".myshopify.com") else f"{shop}.myshopify.com"
        self.url = f"https://{host}/admin/api/{API_VERSION}/graphql.json"
        self.s = requests.Session()
        self.s.headers.update({"X-Shopify-Access-Token": token, "Content-Type": "application/json"})

    def call(self, query, variables=None, tries=8):
        for attempt in range(tries):
            try:
                r = self.s.post(self.url, json={"query": query, "variables": variables or {}}, timeout=120)
            except requests.RequestException:
                time.sleep(2 ** attempt)
                continue
            if r.status_code in (429, 502, 503, 504):
                time.sleep(min(30, 2 ** attempt))
                continue
            r.raise_for_status()
            d = r.json()
            errs = d.get("errors") or []
            if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in errs):
                time.sleep(min(30, 2 ** attempt))
                continue
            if errs:
                raise RuntimeError(json.dumps(errs)[:800])
            cost = (d.get("extensions") or {}).get("cost", {}).get("throttleStatus") or {}
            if cost and cost.get("currentlyAvailable", 1000) < 200:
                time.sleep(max(1.0, (300 - cost["currentlyAvailable"]) / max(cost.get("restoreRate", 50), 1)))
            return d["data"]
        raise RuntimeError("gave up after repeated throttling/network errors")


def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH, encoding="utf-8"))
    return {"products": {}, "collections": {}, "colour_metaobjects": {}, "reviews": {}, "definitions": {}, "location_id": None}


def save_state(state):
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    json.dump(state, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STATE_PATH)


# ================================================================== data -> payloads
class Data:
    def __init__(self):
        P = load_json(os.path.join(ROOT, "output", "leggings_womens", "products.json"))
        self.meta, self.products = P["meta"], P["products"]
        self.reviews = load_json(os.path.join(ROOT, "output", "leggings_womens", "reviews.json"))["families"]
        B = load_json(os.path.join(ROOT, "raw", "leggings_womens", "bundle.json"))
        self.page = B["site_views"]["relevance"][0]["pageProps"]
        self.site_order = {k: [h["objectID"] for pg in v for h in pg["pageProps"]["ssrQuery"]["hits"]] for k, v in B["site_views"].items()}
        self.standalone = B["standalone_collections"]
        cat = os.path.join(ROOT, "raw", "leggings_womens", "reviews")
        self.bv_catalog = {k.lower(): v for k, v in (load_json(os.path.join(cat, "bv_products_catalog.json")) or {}).items()} \
            if os.path.exists(os.path.join(cat, "bv_products_catalog.json")) else {}
        self.page_status = load_json(os.path.join(cat, "product_page_status.json")) if os.path.exists(os.path.join(cat, "product_page_status.json")) else {}
        tax = load_json(os.path.join(ROOT, "shopify_filters", "store_snapshot", "taxonomy_raw.json"))
        tax = tax.get("data", tax)
        leg = next(c for g in ("leggings", "activewear") for c in tax[g]["categories"]["nodes"] if c["id"] == LEGGINGS_CATEGORY)
        self.tax_ids = {a["name"]: {v["name"]: v["id"] for v in (a.get("values") or {}).get("nodes", [])} for a in leg["attributes"]["nodes"] if a.get("name")}
        existing = load_json(os.path.join(ROOT, "shopify_filters", "store_snapshot", "category_metaobjects.json"))
        self.existing_colours = {}
        for n in existing.get("color-pattern", []):
            self.existing_colours.setdefault(n["displayName"], n["id"])
        self.panel = {}
        for g in self.meta["filter_panel"]["groups"]:
            for o in g["options"]:
                self.panel[(g["attribute"], str(o["value"]).lower())] = o["label"]
        self.pt_names = {x["handle"]: x["name"] for x in self.meta["product_type_filters"]}
        self.buckets = [b["range"] for b in self.meta["views"]["default"]["price_buckets"]]
        self.by_handle = {p["algolia_record"]["handle"]: p for p in self.products}
        self.by_oid = {p["algolia_record"]["objectID"]: p for p in self.products}
        self.colour_sku = {}
        for p in self.products:
            sz = p["algolia_record"].get("availableSizes") or []
            sku = sz[0]["sku"] if sz else ""
            self.colour_sku[p["algolia_record"]["handle"]] = sku[: sku.rfind("-")] if "-" in sku else p["algolia_record"].get("sku")

    def label(self, attr, value):
        return self.panel.get((attr, str(value).strip().lower()), str(value).strip())

    def product_payload(self, p, location_id):
        r, pdp, d = p["algolia_record"], p.get("pdp_product") or {}, p.get("description_parsed") or {}
        handle, colour = r["handle"], clean(r.get("colour")) or "Default"
        sizes = sorted(r.get("availableSizes") or [], key=lambda s: SIZE_ORDER.index(s["size"]) if s.get("size") in SIZE_ORDER else 99)
        barcode = {s.get("sku"): s.get("barcode") for s in (pdp.get("availableSizes") or [])}
        size_labels = [SIZE_LABELS.get(s["size"], s["size"].upper()) for s in sizes]
        variants = []
        for i, (s, lab) in enumerate(zip(sizes, size_labels), 1):
            v = {"optionValues": [{"optionName": "Color", "name": colour}, {"optionName": "Size", "name": lab}],
                 "price": str(s.get("price") if s.get("price") is not None else r.get("price")), "sku": s.get("sku"), "position": i,
                 "inventoryPolicy": "DENY", "inventoryItem": {"tracked": True, "sku": s.get("sku")},
                 "inventoryQuantities": [{"locationId": location_id or "gid://shopify/Location/0", "name": "available",
                                          "quantity": max(int(s.get("inventoryQuantity") or 0), 0)}]}
            if r.get("compareAtPrice"):
                v["compareAtPrice"] = str(r["compareAtPrice"])
            if barcode.get(s.get("sku")):
                v["barcode"] = barcode[s["sku"]]
            variants.append(v)
        files = [{"originalSource": m["src"], "contentType": "IMAGE", "alt": f"{clean(r.get('title'))} - {colour}"}
                 for m in sorted(r.get("media") or [], key=lambda m: m.get("position") or 0)]
        mf = self.product_metafields(p)
        tags = [TAG, "gymshark-demo-leggings-womens", f"gymshark-style:{r.get('sku')}", f"gymshark-colour:{r.get('canonicalColour')}",
                "gymshark-view:default" if p.get("in_default_collection_view") else "gymshark-view:discount-sort-only"]
        tags += [f"gymshark-label:{x}" for x in (r.get("labels") or [])]
        payload = {"title": clean(r.get("title")), "handle": handle, "descriptionHtml": pdp.get("description") or r.get("description") or "",
                   "vendor": "Gymshark", "productType": "Leggings", "status": "DRAFT", "tags": tags, "category": LEGGINGS_CATEGORY,
                   "productOptions": [{"name": "Color", "position": 1, "values": [{"name": colour}]},
                                      {"name": "Size", "position": 2, "values": [{"name": x} for x in size_labels]}],
                   "variants": variants, "files": files, "metafields": mf}
        seo = pdp.get("seo") or {}
        if seo.get("title") or seo.get("description"):
            payload["seo"] = {"title": seo.get("title"), "description": seo.get("description")}
        return payload

    def product_metafields(self, p):
        r, pdp, d = p["algolia_record"], p.get("pdp_product") or {}, p.get("description_parsed") or {}
        stats = p.get("pdp_review_statistics") or {}
        en = p.get("bazaarvoice_english_stats") or {}
        guide = (self.meta.get("size_guides") or {}).get(p.get("size_guide_key") or "") or {}
        family_total = next((f["TotalResults"] for f in self.reviews if f["family"] == r.get("sku")), 0)
        vals = {
            "source_url": f"https://www.gymshark.com/products/{r['handle']}", "source_product_id": str(r.get("id")),
            "style_sku": r.get("sku"), "colour_sku": self.colour_sku.get(r["handle"]), "colour_name": clean(r.get("colour")),
            "canonical_colour": r.get("canonicalColour"), "category": r.get("category"), "subcategory": r.get("subcategory"),
            "division": r.get("division"), "segmentation": r.get("segmentation"), "range": r.get("range"), "season": r.get("season"),
            "tier": r.get("tier"), "gender": ", ".join(r.get("gender") or []), "fit": r.get("fit"), "garment_rise": r.get("garmentRise"),
            "garment_length": r.get("garmentLength"), "seam_type": r.get("seamType"), "pattern_type": r.get("patternType"),
            "size_guide_name": r.get("sizeGuide"), "features": [x.strip() for x in (r.get("features") or [])],
            "activities": [x.strip() for x in (r.get("activities") or [])], "labels": r.get("labels") or [],
            "promotional_messaging": r.get("promotionalMessaging"), "is_new_release": r.get("isNewRelease"), "will_restock": r.get("willRestock"),
            "in_stock": r.get("inStock"), "lowest_price": r.get("lowestPrice"), "discount_percentage": r.get("discountPercentage"),
            "popularity": r.get("popularity"), "percent_in_stock": r.get("percentInStock"), "created_at": iso(r.get("createdAt")),
            "published_at": iso(r.get("publishedAt")), "updated_at": iso(r.get("updatedAt")),
            "star_rating": (r.get("rating") or {}).get("average"), "rating_count": (r.get("rating") or {}).get("count"),
            "reviews_en_count": family_total,
            "review_summary": {"site": {k: stats.get(k) for k in ("averageRating", "totalReviews", "recommendedCount", "notRecommendedCount",
                                                                   "ratingDistribution", "secondaryRatingsAverages", "ContextDataDistribution")},
                               "english": {k: en.get(k) for k in ("AverageOverallRating", "TotalReviewCount", "RatingDistribution", "RecommendedCount")},
                               "card_rating": r.get("rating")},
            "collection_position": p.get("position"), "collection_view": "default" if p.get("in_default_collection_view") else "discount-sort-only",
            "sort_positions": p.get("sort_positions"),
            "description_sections": {k: d.get(k) for k in ("intro_heading", "intro_text", "intro_bullets", "size_fit", "materials_care",
                                                             "material_composition", "model_info", "all_models", "notes", "sku_line")},
            "size_and_fit": "\n".join(d.get("size_fit") or []), "materials_and_care": "\n".join(d.get("materials_care") or []),
            "material_composition": "\n".join(d.get("material_composition") or []), "model_info": "\n".join(d.get("model_info") or []),
            "content_blocks": p.get("content_blocks") or [], "fabric_attributes": p.get("fabric_attributes"),
            "size_guide": {k: guide.get(k) for k in ("title", "gender", "productType", "sizesV2", "sizesV2Inch", "fitGuide")} if guide else None,
            "get_the_look": [{k: g.get(k) for k in ("sku", "title", "colour", "handle", "price", "inStock")} for g in (p.get("pdp_get_the_look_products") or [])],
            "colour_swatches": p.get("pdp_colour_picker") or p.get("listing_available_colours") or [],
            "gymshark_collections": r.get("collections") or [], "gendered_collections": r.get("genderedCollections") or [],
            "product_type_collections": [c for c in (r.get("collections") or []) if c in self.pt_names],
            "title_es": r.get("title_es"), "description_es": r.get("description_es"),
        }
        out = []
        for key, typ, _name in PRODUCT_FIELDS:
            v = vals.get(key)
            if v in (None, "", [], {}):
                continue
            out.append({"namespace": NS, "key": key, "type": typ, "value": self.serialise(typ, v)})
        # Gymshark-mirror filter fields (same definitions as the Celeste filter draft)
        price = r.get("price") or 0
        filt = {
            "filter_product_type": [self.pt_names[c] for c in (r.get("collections") or []) if c in self.pt_names],
            "filter_features": [self.label("features", x) for x in (r.get("features") or [])],
            "filter_fit": self.label("fit", r["fit"]) if r.get("fit") else None,
            "filter_rise": self.label("garmentRise", r["garmentRise"]) if r.get("garmentRise") else None,
            "filter_activity": [self.label("activities", x) for x in (r.get("activities") or [])],
            "filter_collection": r.get("range"),
            "filter_discount": f"{r['discountPercentage']}%" if r.get("discountPercentage") else None,
            "filter_price": [f"${lo} - ${hi}" for lo, hi in self.buckets if lo <= price <= hi],
        }
        for key, typ, _name in FILTER_FIELDS:
            v = filt.get(key)
            if v in (None, "", []):
                continue
            out.append({"namespace": "custom", "key": key, "type": typ, "value": self.serialise(typ, v)})
        return out

    @staticmethod
    def serialise(typ, v):
        if typ == "json":
            return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
        if typ.startswith("list."):
            return json.dumps([clean(x) if isinstance(x, str) else x for x in v][:LIST_LIMIT], ensure_ascii=False)
        if typ == "boolean":
            return "true" if v else "false"
        if typ == "number_integer":
            return str(int(round(float(v))))
        if typ == "number_decimal":
            return str(round(float(v), 4))
        if typ == "single_line_text_field":
            return one_line(v, 5000)
        return clean(v)[:TEXT_LIMIT]

    def review_assignments(self):
        """Every review stored once: on the exact reviewed colour if it's one of the 169, else on the style's first product."""
        lead = {}
        for p in sorted(self.products, key=lambda x: (x.get("position") is None, x.get("position") or 0, (x.get("sort_positions") or {}).get("highest_discount") or 0)):
            lead.setdefault(p["algolia_record"].get("sku"), p["algolia_record"]["handle"])
        by_colour = {(v or "").lower(): h for h, v in self.colour_sku.items()}
        out, seen = [], set()
        for fam in self.reviews:
            for rv in fam["Results"]:
                if rv["Id"] in seen:
                    continue
                seen.add(rv["Id"])
                h = by_colour.get((rv.get("ProductId") or "").lower())
                assignment = "exact colour"
                if not h:
                    h, assignment = lead.get(fam["family"]), "style (reviewed colour is not one of the 169)"
                out.append((h, assignment, fam["family"], rv))
        out.sort(key=lambda x: x[3].get("SubmissionTime") or "", reverse=True)
        return out

    def review_fields(self, rv, product_id, assignment, style):
        pid = rv.get("ProductId") or ""
        bv = self.bv_catalog.get(pid.lower()) or {}
        url_handle = None
        m = re.search(r"/products/([^/?#]+)", bv.get("ProductPageUrl") or "")
        if m and (self.page_status.get(m.group(1)) or {}).get("live", m.group(1) in self.by_handle):
            url_handle = m.group(1)
        resp = rv.get("ClientResponses") or []
        rating = int(rv.get("Rating") or 0)
        title = one_line(rv.get("Title"), 250)
        body = clean(rv.get("ReviewText"))
        sub = {k: {"value": v.get("Value"), "label": v.get("ValueLabel"), "scale": v.get("ValueRange"), "name": v.get("Label")}
               for k, v in (rv.get("SecondaryRatings") or {}).items()}
        prof = {v.get("DimensionLabel") or k: v.get("ValueLabel") or v.get("Value") for k, v in (rv.get("ContextDataValues") or {}).items()}
        prof.update({k: (v.get("Value") if isinstance(v, dict) else v) for k, v in (rv.get("AdditionalFields") or {}).items()})
        photos = [((ph.get("Sizes") or {}).get("large") or (ph.get("Sizes") or {}).get("normal") or {}).get("Url") for ph in (rv.get("Photos") or [])]
        rec = rv.get("IsRecommended")
        fields = {
            "summary": one_line(f"{rating}★ {title or (body or '')[:60]}", 250), "review_id": rv["Id"], "rating": str(rating),
            "title": title, "body": body, "author": one_line(rv.get("UserNickname"), 120), "location": one_line(rv.get("UserLocation"), 120),
            "submitted_at": iso(rv.get("SubmissionTime")), "recommends": "Yes" if rec is True else ("No" if rec is False else "Not answered"),
            "product": product_id, "assignment": assignment, "reviewed_colour_sku": pid,
            "reviewed_product_name": one_line(bv.get("Name") or rv.get("OriginalProductName"), 250),
            "reviewed_product_url": f"https://www.gymshark.com/products/{url_handle}" if url_handle else None, "style_sku": style,
            "sub_ratings": json.dumps(sub, ensure_ascii=False) if sub else None, "reviewer_profile": json.dumps(prof, ensure_ascii=False) if prof else None,
            "photos": json.dumps([x for x in photos if x][:LIST_LIMIT]) if any(photos) else None,
            "gymshark_reply": clean("\n".join(x.get("Response", "") for x in resp)) or None,
            "gymshark_reply_date": iso(resp[0].get("Date")) if resp else None,
            "helpful_yes": str(rv.get("TotalPositiveFeedbackCount") or 0), "helpful_no": str(rv.get("TotalNegativeFeedbackCount") or 0),
            "language": rv.get("ContentLocale"), "source": "Gymshark (Bazaarvoice)",
        }
        return [{"key": k, "value": v} for k, v in fields.items() if v not in (None, "")]


# ================================================================== stages
def stage_definitions(admin, state):
    mo = admin.call(Q_MO_DEF, {"type": REVIEW_TYPE})["metaobjectDefinitionByType"]
    if not mo:
        out = admin.call(M_MO_DEF, {"definition": {
            "type": REVIEW_TYPE, "name": "Gymshark Review (demo)", "displayNameKey": "summary",
            "access": {"storefront": "NONE"},
            "fieldDefinitions": [{"key": k, "type": t, "name": n, "required": req} | ({"validations": [{"name": "min", "value": "1"}, {"name": "max", "value": "5"}]} if k == "rating" else {})
                                 for k, t, n, req in REVIEW_FIELDS]}})["metaobjectDefinitionCreate"]
        if out["userErrors"]:
            sys.exit(f"review definition: {out['userErrors']}")
        mo = out["metaobjectDefinition"]
        log("created metaobject definition", REVIEW_TYPE)
    state["definitions"]["review_type_id"] = mo["id"]

    def existing(ns):
        keys, cursor = set(), None
        while True:
            d = admin.call(Q_MF_DEFS, {"ns": ns, "cursor": cursor})["metafieldDefinitions"]
            keys |= {n["key"] for n in d["nodes"]}
            if not d["pageInfo"]["hasNextPage"]:
                return keys
            cursor = d["pageInfo"]["endCursor"]
    have = existing(NS)
    created = 0
    for key, typ, name in PRODUCT_FIELDS + REF_FIELDS:
        if key in have:
            continue
        definition = {"namespace": NS, "key": key, "type": typ, "name": f"Gymshark · {name}", "ownerType": "PRODUCT"}
        if typ == "list.metaobject_reference":
            definition["validations"] = [{"name": "metaobject_definition_id", "value": mo["id"]}]
        out = admin.call(M_MF_DEF, {"definition": definition})["metafieldDefinitionCreate"]
        if out["userErrors"]:
            sys.exit(f"definition {NS}.{key}: {out['userErrors']}")
        created += 1
    have_custom = existing("custom")
    for key, typ, name in FILTER_FIELDS:
        if key not in have_custom:
            out = admin.call(M_MF_DEF, {"definition": {"namespace": "custom", "key": key, "type": typ, "name": name, "ownerType": "PRODUCT"}})["metafieldDefinitionCreate"]
            if out["userErrors"]:
                sys.exit(f"definition custom.{key}: {out['userErrors']}")
            created += 1
    log(f"definitions ready ({created} created)")


def stage_colours(admin, state, data):
    needed = sorted({COLOR_LABEL.get((p["algolia_record"].get("canonicalColour") or "").lower()) for p in data.products} - {None})
    for label in needed:
        if label in state["colour_metaobjects"]:
            continue
        if label in data.existing_colours:
            state["colour_metaobjects"][label] = data.existing_colours[label]
            continue
        fields = [{"key": "label", "value": label}, {"key": "color", "value": COLOR_HEX[label]},
                  {"key": "color_taxonomy_reference", "value": json.dumps([data.tax_ids["Color"][COLOR_BASE[label]]])},
                  {"key": "pattern_taxonomy_reference", "value": data.tax_ids["Pattern"]["Solid"]}]
        out = admin.call(M_UPSERT_MO, {"handle": {"type": "shopify--color-pattern", "handle": label.lower()}, "metaobject": {"fields": fields}})["metaobjectUpsert"]
        if out["userErrors"]:
            sys.exit(f"colour {label}: {out['userErrors']}")
        state["colour_metaobjects"][label] = out["metaobject"]["id"]
    save_state(state)
    log("colour values ready:", ", ".join(needed))


def ensure_unpublished(admin, gid):
    node = admin.call(Q_PUBS, {"id": gid})["node"]
    live = [n["publication"]["id"] for n in (node or {}).get("resourcePublicationsV2", {}).get("nodes", []) if n["isPublished"]]
    if live:
        admin.call(M_UNPUBLISH, {"id": gid, "input": [{"publicationId": x} for x in live]})
    return len(live)


def stage_products(admin, state, data, limit):
    done = 0
    for p in data.products:
        handle = p["algolia_record"]["handle"]
        if handle in state["products"]:
            continue
        existing = admin.call(Q_PRODUCT, {"handle": handle})["productByIdentifier"]
        if existing and TAG not in existing["tags"]:
            log(f"SKIP {handle}: a non-demo product already uses this handle")
            continue
        payload = data.product_payload(p, state["location_id"])
        colour = COLOR_LABEL.get((p["algolia_record"].get("canonicalColour") or "").lower())
        if colour and state["colour_metaobjects"].get(colour):
            payload["metafields"].append({"namespace": "shopify", "key": "color-pattern", "type": "list.metaobject_reference",
                                          "value": json.dumps([state["colour_metaobjects"][colour]])})
        out = admin.call(M_PRODUCT_SET, {"input": payload, "identifier": {"handle": handle}})["productSet"]
        if out["userErrors"]:
            log(f"ERROR {handle}: {json.dumps(out['userErrors'])[:600]}")
            continue
        prod = out["product"]
        unpublished = ensure_unpublished(admin, prod["id"])
        state["products"][handle] = prod["id"]
        save_state(state)
        done += 1
        log(f"product {len(state['products'])}/{len(data.products)} {handle} variants={prod['variantsCount']['count']} media={prod['mediaCount']['count']}"
            + (f" (removed from {unpublished} channels)" if unpublished else ""))
        if limit and done >= limit:
            break


def stage_collections(admin, state, data):
    pp = data.page
    header = (((pp.get("collectionContent") or {}).get("fields") or {}).get("header") or {}).get("fields") or {}
    specs = [(f"{COLLECTION_PREFIX}leggings-womens", pp.get("title") or "Leggings", data.site_order["relevance"],
              f"<p>{html.escape(clean(header.get('description')) or '')}</p>", pp.get("meta") or {}),
             (f"{COLLECTION_PREFIX}leggings-womens-discount-high-to-low", f"{pp.get('title') or 'Leggings'} (Discount: High to Low)",
              data.site_order["highest_discount"], "", {})]
    for s in data.standalone:
        specs.append((f"{COLLECTION_PREFIX}{s['handle']}", s["name"], [o for o in s["site_order"] if o in data.by_oid], "", s.get("site_pages", [{}])[0].get("meta") or {}))
    for handle, title, order, desc, meta in specs:
        ids = [state["products"][data.by_oid[o]["algolia_record"]["handle"]] for o in order
               if o in data.by_oid and data.by_oid[o]["algolia_record"]["handle"] in state["products"]]
        if not ids:
            continue
        cid = state["collections"].get(handle) or (admin.call(Q_COLLECTION, {"handle": handle})["collectionByIdentifier"] or {}).get("id")
        if not cid:
            inp = {"title": title, "handle": handle, "descriptionHtml": desc, "sortOrder": "MANUAL"}
            if meta.get("title") or meta.get("description"):
                inp["seo"] = {"title": meta.get("title"), "description": meta.get("description")}
            out = admin.call(M_COLLECTION_CREATE, {"input": inp})["collectionCreate"]
            if out["userErrors"]:
                log(f"ERROR collection {handle}: {out['userErrors']}")
                continue
            cid = out["collection"]["id"]
            ensure_unpublished(admin, cid)
        for i in range(0, len(ids), 250):
            out = admin.call(M_COLLECTION_ADD, {"id": cid, "productIds": ids[i:i + 250]})["collectionAddProducts"]
            if out["userErrors"] and not all("already" in (e.get("message") or "").lower() for e in out["userErrors"]):
                log(f"collection add {handle}: {out['userErrors']}")
        for i in range(0, len(ids), 250):
            moves = [{"id": pid, "newPosition": str(i + j)} for j, pid in enumerate(ids[i:i + 250])]
            admin.call(M_COLLECTION_REORDER, {"id": cid, "moves": moves})
        state["collections"][handle] = cid
        save_state(state)
        log(f"collection {handle}: {len(ids)} products")


def stage_reviews(admin, state, data, batch=8):
    assignments = data.review_assignments()
    pending = [a for a in assignments if a[3]["Id"] not in state["reviews"] and a[0] in state["products"]]
    log(f"reviews: {len(assignments)} total, {len(pending)} to upload")
    for i in range(0, len(pending), batch):
        chunk = pending[i:i + batch]
        parts, variables = [], {}
        for j, (h, assignment, style, rv) in enumerate(chunk):
            parts.append(f"r{j}: metaobjectUpsert(handle: $h{j}, metaobject: $m{j}) {{ metaobject {{ id }} userErrors {{ field message }} }}")
            variables[f"h{j}"] = {"type": REVIEW_TYPE, "handle": f"gs-review-{rv['Id']}"}
            variables[f"m{j}"] = {"fields": data.review_fields(rv, state["products"][h], assignment, style)}
        decl = ", ".join(f"$h{j}: MetaobjectHandleInput!, $m{j}: MetaobjectUpsertInput!" for j in range(len(chunk)))
        res = admin.call(f"mutation({decl}) {{ {' '.join(parts)} }}", variables)
        for j, (h, _a, _s, rv) in enumerate(chunk):
            out = res[f"r{j}"]
            if out["userErrors"]:
                log(f"review {rv['Id']}: {out['userErrors']}")
            else:
                state["reviews"][rv["Id"]] = [out["metaobject"]["id"], h]
        if (i // batch) % 25 == 0:
            save_state(state)
            log(f"reviews uploaded {len(state['reviews'])}/{len(assignments)}")
    save_state(state)
    # product fields: newest first, 1024 per field
    per_product = {}
    for h, _a, _s, rv in assignments:
        if rv["Id"] in state["reviews"]:
            per_product.setdefault(h, []).append(state["reviews"][rv["Id"]][0])
    sets = []
    for h, ids in per_product.items():
        sets.append({"ownerId": state["products"][h], "namespace": NS, "key": "reviews", "type": "list.metaobject_reference",
                     "value": json.dumps(ids[:REF_LIST_LIMIT])})
        if len(ids) > REF_LIST_LIMIT:
            sets.append({"ownerId": state["products"][h], "namespace": NS, "key": "reviews_more", "type": "list.metaobject_reference",
                         "value": json.dumps(ids[REF_LIST_LIMIT:2 * REF_LIST_LIMIT])})
    for i in range(0, len(sets), 10):
        out = admin.call(M_METAFIELDS_SET, {"metafields": sets[i:i + 10]})["metafieldsSet"]
        if out["userErrors"]:
            log(f"review fields: {out['userErrors']}")
    log(f"review fields set on {len(per_product)} products")


def stage_siblings(admin, state, data):
    sets = []
    for p in data.products:
        h = p["algolia_record"]["handle"]
        if h not in state["products"]:
            continue
        sib = [state["products"][c.get("handle")] for c in (p.get("pdp_colour_picker") or []) if c.get("handle") in state["products"] and c.get("handle") != h]
        if sib:
            sets.append({"ownerId": state["products"][h], "namespace": NS, "key": "colour_siblings", "type": "list.product_reference",
                         "value": json.dumps(sib[:LIST_LIMIT])})
    for i in range(0, len(sets), 25):
        out = admin.call(M_METAFIELDS_SET, {"metafields": sets[i:i + 25]})["metafieldsSet"]
        if out["userErrors"]:
            log(f"siblings: {out['userErrors']}")
    log(f"colour siblings linked on {len(sets)} products")


def stage_verify(admin, state, data):
    q = """query($cursor: String) { products(first: 50, after: $cursor, query: "tag:gymshark-demo") { nodes {
      id handle status variantsCount { count } mediaCount { count } totalInventory
      resourcePublicationsV2(first: 20) { nodes { isPublished } }
      reviews: metafield(namespace: "gymshark", key: "reviews") { jsonValue }
      reviewsMore: metafield(namespace: "gymshark", key: "reviews_more") { jsonValue }
      filterPrice: metafield(namespace: "custom", key: "filter_price") { value }
      sizeGuide: metafield(namespace: "gymshark", key: "size_guide") { id } }
      pageInfo { hasNextPage endCursor } } }"""
    nodes, cursor = [], None
    while True:
        d = admin.call(q, {"cursor": cursor})["products"]
        nodes += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cursor = d["pageInfo"]["endCursor"]
    expected = {p["algolia_record"]["handle"]: p for p in data.products}
    report = {"store_products_tagged": len(nodes), "expected_products": len(expected),
              "not_draft": [n["handle"] for n in nodes if n["status"] != "DRAFT"],
              "published_somewhere": [n["handle"] for n in nodes if any(x["isPublished"] for x in n["resourcePublicationsV2"]["nodes"])],
              "variants_store": sum(n["variantsCount"]["count"] for n in nodes),
              "variants_expected": sum(len(p["algolia_record"].get("availableSizes") or []) for p in data.products),
              "media_store": sum(n["mediaCount"]["count"] for n in nodes),
              "media_expected": sum(len(p["algolia_record"].get("media") or []) for p in data.products),
              "reviews_linked": sum(len(n["reviews"]["jsonValue"] if n["reviews"] else []) + len(n["reviewsMore"]["jsonValue"] if n["reviewsMore"] else []) for n in nodes),
              "reviews_expected": len(data.review_assignments()), "missing_products": sorted(set(expected) - {n["handle"] for n in nodes}),
              "missing_price_filter": [n["handle"] for n in nodes if not n["filterPrice"]],
              "missing_size_guide": [n["handle"] for n in nodes if not n["sizeGuide"]],
              "collections": {}}
    for handle in state["collections"]:
        c = admin.call(Q_COLLECTION, {"handle": handle})["collectionByIdentifier"]
        report["collections"][handle] = (c or {}).get("productsCount", {}).get("count")
    path = os.path.join(HERE, "state", f"verify_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    json.dump(report, open(path, "w", encoding="utf-8"), indent=1)
    ok = (report["store_products_tagged"] == report["expected_products"] and not report["not_draft"] and not report["published_somewhere"]
          and report["variants_store"] == report["variants_expected"] and report["reviews_linked"] == report["reviews_expected"])
    log("VERIFY", "PASS" if ok else "CHECK", json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in report.items() if k != "collections"}))
    log("collections", json.dumps(report["collections"]))
    return report


def delete_demo(admin):
    phrase = "DELETE GYMSHARK DEMO"
    if input(f"This permanently deletes all products tagged {TAG}, {COLLECTION_PREFIX}* collections and {REVIEW_TYPE} entries on {STORE}. Type '{phrase}': ").strip() != phrase:
        sys.exit("Cancelled.")
    while True:
        d = admin.call("""{ products(first: 50, query: "tag:gymshark-demo") { nodes { id handle tags } } }""")["products"]["nodes"]
        d = [n for n in d if TAG in n["tags"]]
        if not d:
            break
        for n in d:
            admin.call(M_PRODUCT_DELETE, {"input": {"id": n["id"]}})
            log("deleted product", n["handle"])
    for c in admin.call("""{ collections(first: 100, query: "handle:gymshark-demo-*") { nodes { id handle } } }""")["collections"]["nodes"]:
        if c["handle"].startswith(COLLECTION_PREFIX):
            admin.call(M_COLLECTION_DELETE, {"input": {"id": c["id"]}})
            log("deleted collection", c["handle"])
    while True:
        mos = admin.call("""{ metaobjects(type: "gymshark_review", first: 250) { nodes { id } } }""")["metaobjects"]["nodes"]
        if not mos:
            break
        for m in mos:
            admin.call(M_MO_DELETE, {"id": m["id"]})
        log(f"deleted {len(mos)} review entries")
    if os.path.exists(STATE_PATH):
        os.replace(STATE_PATH, STATE_PATH + f".deleted_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}")
    log("demo data removed (field definitions left in place; remove them in Settings > Custom data if you want)")


# ================================================================== dry run
def dry_run(data):
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    problems, sizes = [], []
    sample = None
    for p in data.products:
        payload = data.product_payload(p, "gid://shopify/Location/DRYRUN")
        sample = sample or payload
        for m in payload["metafields"]:
            n = len(m["value"].encode("utf-8"))
            sizes.append((n, m["key"], p["algolia_record"]["handle"]))
            limit = JSON_LIMIT if m["type"] == "json" else TEXT_LIMIT
            if n > limit:
                problems.append(f"{p['algolia_record']['handle']} {m['namespace']}.{m['key']} is {n} bytes (limit {limit})")
            if m["type"].startswith("list.") and len(json.loads(m["value"])) > LIST_LIMIT:
                problems.append(f"{p['algolia_record']['handle']} {m['key']} has more than {LIST_LIMIT} items")
        if len(payload["files"]) > 250:
            problems.append(f"{p['algolia_record']['handle']} has {len(payload['files'])} images")
    assignments = data.review_assignments()
    per = {}
    big_body = 0
    rows = []
    for h, assignment, style, rv in assignments:
        per[h] = per.get(h, 0) + 1
        fields = data.review_fields(rv, "gid://shopify/Product/DRYRUN", assignment, style)
        for f in fields:
            if len(str(f["value"]).encode("utf-8")) > TEXT_LIMIT:
                big_body += 1
        prod = data.by_handle[h]["algolia_record"]
        fd = {f["key"]: f["value"] for f in fields}
        rows.append({"product_handle": h, "product_title": prod.get("title"), "product_colour": prod.get("colour"), "rating": fd.get("rating"),
                     "title": fd.get("title"), "body": fd.get("body"), "reviewer_name": fd.get("author"), "reviewer_location": fd.get("location"),
                     "review_date": (fd.get("submitted_at") or "")[:10], "recommends": fd.get("recommends"),
                     "photo_urls": ",".join(json.loads(fd["photos"])) if fd.get("photos") else "", "reply": fd.get("gymshark_reply"),
                     "reply_date": (fd.get("gymshark_reply_date") or "")[:10], "review_id": fd.get("review_id"),
                     "reviewed_colour_sku": fd.get("reviewed_colour_sku"), "linked_by": assignment})
    with open(os.path.join(HERE, "review_app_import.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    json.dump(sample, open(os.path.join(HERE, "preview", "sample_product_payload.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sizes.sort(reverse=True)
    summary = {"products": len(data.products), "variants": sum(len(p["algolia_record"].get("availableSizes") or []) for p in data.products),
               "images": sum(len(p["algolia_record"].get("media") or []) for p in data.products),
               "metafields_per_product_avg": round(sum(1 for _ in sizes) / len(data.products), 1),
               "largest_metafields_bytes": sizes[:5], "reviews": len(assignments),
               "reviews_exact_colour": sum(1 for a in assignments if a[1] == "exact colour"),
               "products_with_reviews": len(per), "products_needing_second_review_field": [h for h, n in per.items() if n > REF_LIST_LIMIT],
               "review_values_over_64kb": big_body, "collections": 2 + len(data.standalone), "problems": problems}
    json.dump(summary, open(os.path.join(HERE, "preview", "dry_run_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    print("DRY RUN only. Nothing was sent to Shopify. Review preview/ then run with --apply --confirm celestelamour.com --limit 1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--delete-demo", action="store_true")
    ap.add_argument("--confirm", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--stage", default="all", choices=["all", "definitions", "colours", "products", "collections", "reviews", "siblings", "verify"])
    ap.add_argument("--location-name", default="")
    ap.add_argument("--env-file", default=DEFAULT_ENV)
    a = ap.parse_args()
    data = Data()
    if not (a.apply or a.verify or a.delete_demo):
        return dry_run(data)
    admin = Admin(*load_env(a.env_file))
    shop = admin.call(Q_SHOP)
    if STORE not in (shop["shop"]["primaryDomain"]["host"], shop["shop"]["myshopifyDomain"]):
        sys.exit(f"Connected store is {shop['shop']['primaryDomain']['host']}; refusing.")
    state = load_state()
    if a.verify:
        return stage_verify(admin, state, data)
    if a.confirm != STORE:
        sys.exit(f"Writes need --confirm {STORE}")
    if a.delete_demo:
        return delete_demo(admin)
    if not state.get("location_id"):
        locs = [l for l in shop["locations"]["nodes"] if l["isActive"] and (not a.location_name or l["name"] == a.location_name)]
        locs.sort(key=lambda l: not l["fulfillsOnlineOrders"])
        state["location_id"] = locs[0]["id"]
        state["location_name"] = locs[0]["name"]
        save_state(state)
    stages = ["definitions", "colours", "products", "collections", "reviews", "siblings", "verify"] if a.stage == "all" else [a.stage]
    for st in stages:
        log(f"--- stage {st}")
        if st == "definitions":
            stage_definitions(admin, state)
        elif st == "colours":
            stage_colours(admin, state, data)
        elif st == "products":
            stage_products(admin, state, data, a.limit)
            if a.limit:
                log("limit reached: stopping after products (re-run without --limit to continue)")
                break
        elif st == "collections":
            stage_collections(admin, state, data)
        elif st == "reviews":
            stage_reviews(admin, state, data)
        elif st == "siblings":
            stage_siblings(admin, state, data)
        elif st == "verify":
            stage_verify(admin, state, data)
        save_state(state)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
