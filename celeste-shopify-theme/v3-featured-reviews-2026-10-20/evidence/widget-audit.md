# V3 review widget audit

Read-only audit on October 20, 2026. No Shopify or widget implementation changes were made by this audit.

## Files inspected

- `celeste-shopify-theme/sections/celeste-product-reviews.liquid`: older local copy. Do not deploy this wholesale.
- `celeste-shopify-theme/v4-draft-2026-10-20/before/sections/celeste-product-reviews.liquid`: October 20 pre-V4 snapshot; materially newer than the root copy. Parent agent must compare with fresh Shopify content before editing.
- `celeste-ad-workflow/sources/review-config.json`
- `celeste-ad-workflow/sources/reviews-pool.json`
- `celeste-ad-workflow/sources/reviews-batch-1.csv`, `reviews-batch-2.csv`
- `celeste-ad-workflow/REVIEW-RESEARCH.md`

## Existing behavior in the October 20 snapshot

1. `product.metafields.custom.celeste_reviews.value` server-renders compact review objects and clears the category CSV list. However, the data-source setting and single CSV URL remain in place; adding this metafield alone does not reliably prevent the import from replacing the server-rendered cards.
2. Without that product metafield, leggings pull two category-wide CSVs, merge/deduplicate them, override product matching to `all_reviews`, deterministically shuffle by product ID, then select 300.
3. The default sort is `images`, sorting first by image presence, then rating. Other sorts include recent, helpful, high rating and low rating. CSV row order alone therefore cannot guarantee a featured 30.
4. Sorting runs inside the section closure; a separate script that only reorders DOM nodes will be undone by filters/load-more/update.
5. Browser state stores sort/search/filter values per pathname and section. Existing stored sort choices should continue to work.
6. Product metafields `custom.pdp_rating`, `custom.pdp_review_count`, and `custom.pdp_rating_suffix` override displayed aggregate values. They must remain unchanged.
7. The compact server-rendered record supports one image (`img`) but has no video renderer or source-attribution field in this snapshot.
8. The CSV renderer supports up to three images and an external video link. Its `hasImage` flag and image-only filter are image-based, so a video-only review would need explicit media semantics.

## Existing pool provenance

The local pool contains 4,000 rows. Of these, 172 have images; none have videos. The 172 first-image URLs are distinct and Shopify-hosted; 149 associated rows have five stars and 23 have four stars. All 172 have a `verified_buyer=yes` flag, but all rows are labeled `source=csv_import` with no original review URL. These fields do not authenticate a purchase, exact-SKU relevance, or the reviewer-to-photo pairing.

Earlier research already documents that these are category-wide records under a legacy handle, with some fleece/scrunch references that are not established for the SINOPHANT supplier product. That pool can support an inventory audit, but it is not sufficient evidence to describe 30 chosen records as independently verified customer proof.

## Safest scoped implementation

- Use freshly read Shopify theme files and preserve their checksum baselines.
- Keep this change conditional on V3 product ID `8021469331507` and/or the exact requested V3 handle. Do not change shared category CSVs, source selection, counts, or ordering for other products.
- Prefer a separate V3-only featured-review manifest with stable source review IDs, original title/body, displayed excerpt, author/date/rating, exact product/source URL, media source and local asset association. Keep the untouched originals in the evidence archive.
- Exclude entries lacking a real review-to-media association. Do not attach unrelated gallery photos to review text.
- If 30 verified candidates exist, inject them into the current widget only with an explicit featured rank; add a V3-only “Featured” default option that sorts those IDs first and leaves existing sorting/filter options available. Do not falsify ratings/helpful counts/dates to force ordering.
- Deduplicate by source review ID against existing product records. Keep remaining reviews available rather than replacing the whole history with 30 selected positives.
- Render visible supplier/source attribution for outside-store reviews. Removing an incidental brand name from the excerpt should not hide where the review was collected or imply a Celeste purchase.
- Preserve any unchanged legacy review aggregate and label selected cards as featured reviews; do not recalculate the store's aggregate from the selected subset.
- Video support should use the verified review's actual media URL, a poster if available, controls, and a source link; no autoplay.

## QA acceptance

Confirm exactly 30 unique featured IDs only if 30 verified eligible entries exist; each must have a real associated image/video. Check the first displayed order, subsequent load-more pages, filtering, explicit alternate sorts, source links, image modal/video controls, mobile overflow, and unchanged aggregates. Compare an unrelated product and V4 to prove the scope. All storefront checks must use CelesteQAbot.

If fewer than 30 eligible media reviews exist, report that precise gap rather than filling with unverified imports, competitor-product reviews, fabricated text, or mismatched images.

## Fresh API file follow-up

Parent saved identical live/draft section copies under `before/{live,draft}/sections/celeste-product-reviews.liquid`, checksum `fd571bc5b71987e5b82c4f7083893466`. These were inspected directly. The key behavior above matches the fresh files. Parent's live product read found no `custom.celeste_reviews` on V3.

The current compact metafield renderer consumes:

```text
id  review ID
n   reviewer display name
r   rating
t   title
b   body
d   displayed date
sd  sorting date
v   verified flag (NOT video)
inc incentivized flag
sz  purchased size
us  usual size
h   height text
hg  height group
w   weight text
bt  body type
f   fit enum
c   color
kw  keywords
img single image URL
hc  helpful count
```

It does not render source URL/source label, an image array, or video. Also, a missing fit value currently defaults to “True to size”; avoid putting new supplier records through this path without explicit unknown-fit handling.

Given the current lack of product-specific review data, the least invasive implementation is a **new V3-only featured supplier review section immediately before the existing widget**. This can display verified same-author media and source links, retain the entire legacy review area and all existing counts, and avoid the CSV import race. Use a new asset/snippet/section namespace and the exact V3 ID gate. A heading such as “Featured reviews with customer photos” plus an immediate supplier-source disclosure makes the selected subset clear.

Recommended new manifest fields:

```text
source_review_id, source_url, source_product_asin, source_product_label
reviewer_name, rating, review_date, purchased_variant
excerpt, editorial_omissions, featured_rank
images: [{url, alt, source_url}]
video: {url, poster_url, source_url} or null
source_verified_purchase, fit_reported, source_capture_path
```

Keep `source_verified_purchase` separate from a storefront verified-buyer badge. Do not default missing measurements, fit, purchase status, or helpful counts. Keep source originals in the evidence archive; public excerpt edits can remove incidental brand mentions without hiding source attribution.
