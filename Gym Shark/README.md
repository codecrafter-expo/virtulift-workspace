# Gymshark Women's Leggings: Full Collection Scrape

Source: https://www.gymshark.com/collections/leggings/womens (US store, USD)
Snapshot: see `scraped_at` in the workbook README sheet or `output/leggings_womens/checks.json`.

## What's in `output/leggings_womens/`

| File | Use it for |
|---|---|
| `gymshark_leggings_womens.xlsx` | Everything, one sheet per table (README sheet lists every validation check) |
| `csv/*.csv` | The same tables as UTF-8 CSV (import into Shopify, Sheets, a database) |
| `products.json` | Full nested record per product, including the untouched source data (Algolia record, PDP data, Contentful blocks, review stats) plus filter maps and sort positions |
| `reviews.json` | Raw Bazaarvoice review payloads per style family |
| `checks.json` | Build-time validation results against the live site |
| `filter_parity_report.json` | Live filter/sort parity test results plus drift since the scrape |

## Sheets

| Sheet | One row per | Key columns |
|---|---|---|
| products | product-colour (each colour is its own Shopify product) | position, page, title, colour, price/compare-at/discount, fit, rise, length, features, activities, range, season, sizes in/out of stock, star rating and counts, parsed description (intro, size & fit, materials & care, composition, model info), feature cards, promotion, fabric attributes, size guide, colour picker, collections, `sort_pos_*`, `filter_*` |
| variants_sizes | size | Shopify variant id, SKU, barcode, price, in stock, inventory |
| images | gallery image | position, src (full-resolution CDN URL), width, height, alt, featured |
| colour_swatches | product × sibling colour | PDP colour-picker order, colour SKU, name, canonical colour, swatch image, stock |
| reviews | English review (deduped) | rating, title, text, recommended, date, sub-ratings (value, sizing, squat-proof, length, comfort…), reviewer age/height/usual size/body type/activity, photo URLs, Gymshark reply |
| review_stats | product | star distribution, recommended counts, sub-rating averages, English-only and all-language averages/counts |
| reviewer_context | product × reviewer attribute value | distribution counts (e.g. Usual Size = M: 79) |
| filter_panel | filter option as rendered on the site | group order, label, URL parameter, product count |
| filter_panel_by_sort | filter group | whether the group appears under each sort option |
| filters | filter value × view | site count, local count, membership match, display rank, working URL |
| product_filters | product × filter value | long-form map for filtering |
| collections | product × collection relationship | main collection position, Product Type filter (both views, with positions), standalone product-type pages, every Shopify collection |
| collections_summary | collection | site vs dataset counts for both views |
| sort_orders | product | position under all 5 sort options |
| collection_page | field | SEO title/description/body, header, FAQ, carousels, hero tile, sub-category tiles |
| size_guides | size row × unit (cm/in) | SIZE, UK, US, EU, WAIST, SHORT/REGULAR/TALL LEG |
| size_guide_fit_guide | fit-guide card | leg lengths, rise, how to measure |
| content_blocks | PDP content card | "Designed for", feature cards, promo/disclaimer blocks, collection cards, media URLs |
| get_the_look | product × recommended outfit item | SKU, handle, price, stock |

## Reproducing the site's filter results

Filtering must follow the site's rules, which `filter_engine.py` implements and the parity test proves:

- **OR inside a filter, AND across filters.** Colour = Black + Pink returns either colour; adding Size = S keeps only those with S in stock.
- **Size filters in-stock sizes only** (`sizeInStock`).
- **Price ranges are inclusive** and built by the site's own bucket algorithm ($10–20, $20–30, $30–50, $50–75). A $20 item appears in both $10–20 and $20–30.
- **Counts next to each option ignore that filter's own selection** (disjunctive faceting).
- **Product Type** = the `collections` field (e.g. `high-waisted-leggings`), filtered within this page.
- **The sort option changes results:**
  - Relevancy, Price Low→High, Price High→Low and Newest show the same product set.
  - **Discount: High to Low shows extra clearance products** (flagged `only_in_discount_sort_view`).
  - **Rise cannot be filtered under the Price and Newest sorts.** The live site returns 0 products, and the engine does the same.
- **Each filter group displays at most 16 values**, so lower-ranked "Collection" values exist but aren't clickable.
- **Length, Gender and Seam Type are stored but aren't live filters** on this page. The site ignores them in URLs.

In a spreadsheet: filter the `products` sheet using the `filter_*` columns (values separated by ` | `). In Python:

```python
from filter_engine import Catalog
cat = Catalog("output/leggings_womens/products.json")
res = cat.search({"canonicalColour": ["black", "pink"], "sizeInStock": ["s"], "price": ["50-75"]})
counts = cat.facet_counts({"canonicalColour": ["black"]})          # the numbers shown next to each option
res_discount = cat.search({"collections": ["squat-proof"]}, sort="highest_discount")
```

## Site notes

- The `?page=` parameter is **0-indexed**: `?page=0` shows products 1–60, and `?page=1` (the link you shared) shows products 61–120.
- Each colour is a separate product with its own reviews link, but **reviews are shared across all colours of a style** (the review family = style SKU). The `reviews` sheet stores each review once; join on `review_family`.
- **Star rating on the product card** (`star_rating`, `rating_count`) comes from Gymshark's listing data and counts all languages. **The review list on the product page** is English-only (`reviews_en_count`, `bv_average_rating_en`).
- Upstream anomaly: one product's listing rating count doesn't match its reviews (Legacy Leggings blue shows 1,570 vs 16 real). It's flagged with `listing_rating_matches_reviews = False`.
- **Fabric attributes** (compression, softness, stretch…) are embedded in the site code but currently hidden on the site by a feature flag (`fabric_attributes_displayed_on_site`).
- **The catalogue changes during the day.** Products enter and leave the collection and stock moves, so use the snapshot timestamp.

## Re-running

```bash
python scraper.py --refresh      # fresh scrape (~4 min); raw responses cached under raw/
python build_outputs.py          # rebuild JSON/CSV/XLSX and run validation checks
python verify_filters.py         # live parity test + drift report
```

Other collections: `python scraper.py --collection sports-bras --gender womens --refresh`, then the same `--collection/--gender` flags for the other two scripts.


## Added: images, 4-5★ reviews, review insights, Celeste filter draft

| Folder | What's inside |
|---|---|
| `images/leggings_womens/` | All 1,085 product gallery images (295 MB), one folder per product handle. `manifest.csv` links every file to its product, position, source URL, pixel size and SHA-256. Re-run: `python download_images.py` (resumable). |
| `reviews_4_5_star/leggings_womens/` | `Gymshark_Leggings_4-5_Star_Reviews.xlsx` (+ CSVs): 6,499 English 4★ and 5★ reviews, one row per review. Each row carries the exact reviewed colour SKU and a live product link, or a clear flag when that colour's page is gone. `Review_Product_Links` lists every product page showing each review; `Products` has per-product counts; `checks.json` holds 11 validation checks. Re-run: `python build_review_workbook.py`. |
| `review_insights/` | `REVIEW_INSIGHTS.md`: what shoppers love and complain about (scrunch-bum, seamless, cut-and-sew), fit and sizing, winning styles, colours and prices, and FTC-safe ad and PDP directions for Celeste. `data/` holds the analysis tables; `method/` holds the exact search patterns, matched review IDs and fact-check scripts. Inputs rebuilt with `python prep_analysis_data.py`. |
| `shopify_filters/` | DRAFT only, nothing applied to celestelamour.com. `FILTER_PLAN.md` (rollout and rollback), `Celeste_Leggings_Filters_DRAFT.xlsx` (Approve columns), `planned_changes.json`, `apply_filters.py` (dry-run by default), `store_snapshot/` (read-only store snapshot), `work/` (agent proposals, corrections and notes). |

Note on reviews: Gymshark shows a style's reviews on every colour of that style. The workbook stores each review once, linked to the colour that was reviewed and to all dataset pages where it appears.
Note on squat-proof ratings: Gymshark's squat-proof sub-rating is unreliable before 2024-10-21. Use the report's post-2024-10-21 figures, not `avg_squat_proof` in `quant_summary.json`.
