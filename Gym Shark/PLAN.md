# Gymshark Women's Leggings: Scrape Plan

Target: https://www.gymshark.com/collections/leggings/womens (US store, USD)

## 1. How the site works (found during scouting)

| Layer | Source | Notes |
|---|---|---|
| Collection grid + filters | Algolia app `2DEAES0CUO`, index `production_us_products_v2` (public search key from site JS) | Collection = facetFilter `genderedCollections:f_leggings` → **120 hits**, 60/page, 2 pages. One hit = one product-colour (each colour is its own Shopify product). |
| Server-rendered page | `__NEXT_DATA__.props.pageProps.ssrQuery` on `/collections/leggings/womens?page=N` | Ground truth for membership, order, facet counts. |
| Filters requested | `product-type, sizeInStock, canonicalColour, discountPercentage, patternType, fit, price, collections, features, activities, range, garmentRise` | `maxValuesPerFacet: 20` in UI. `collections` and `product-type` are hidden from the panel. |
| Filter panel order and labels | `gender, size, features(Features), fit(Fit), garmentLength(Length), garmentRise(Rise), activities(Activity), range(Collection), canonicalColour(Colour), patternType(Pattern), discountPercentage(Discount), price(Price)` | Size is `sizeInStock` (in-stock sizes only). Price uses range buckets via `filters: price:A TO B`. |
| Filter logic | Disjunctive faceting: OR within one filter, AND across filters. Each filter's counts are computed with the other active filters applied. | URL form: `?canonicalColour=black,pink&fit=regular` |
| Product-type links | 8 sub-collections: high-waisted-leggings, flared-leggings, ruched-bum, seamless-leggings, squat-proof, leggings-with-pockets, tall-leggings, petite-leggings | Each is its own collection: `genderedCollections:f_<handle>` |
| Sort | Replica suffixes: relevance `""`, `_lowtohigh`, `_hightolow`, `_newest`, `_highest_discount` | `_highest_discount` returns 162, not 120 (anomaly to verify). |
| PDP | `/products/<handle>` → `productData` | Description HTML (size and fit, model, material), size barcodes, season/division/segmentation, colour siblings, get-the-look, Contentful feature cards, review stats. |
| Reviews | Bazaarvoice proxy `reviews.api.gymshark.com/data/reviews.json` (passkey from site JS) | `Filter=ProductId:<STYLE-COLOUR>`, `ContentLocale:en*`, Limit≤100. Reviews expand across the whole style family. |
| Stars on cards | Algolia `rating {average, count}` | |

## 2. Pipeline stages

1. **Site ground truth**: fetch SSR pages 1..nbPages. Save hit order, facets, product-type links, SEO.
2. **Algolia replication**: the same query the site sends, with `attributesToRetrieve=*` to get full records. Assert the ID set and order match SSR.
3. **Sort orders**: position of every product under all 5 sorts.
4. **Filters**: for every filter attribute, get all values with counts (no 20 cap, but flag top-20 as UI-visible). For every value, fetch member IDs from Algolia. Cross-check against the product's own attribute values. Compute price buckets with the site's own bucket algorithm.
5. **Collections**: main collection (with position), 8 product-type sub-collections (membership, plus SSR count check), and every Shopify collection or gendered collection each product belongs to.
6. **PDP**: all 120 product pages. Parse the description into intro, size and fit, model info, material and care. Also collect barcodes, colour siblings, get-the-look, Contentful "designed for" feature cards, and SEO.
7. **Reviews**: every English review (site parity), per style family, deduped. Verify each colour's TotalResults matches its family. Collect stats: rating distribution, recommended counts, secondary ratings (value, sizing, squat-proof, length, comfort) and reviewer context distributions.
8. **Images**: full gallery per product (src, width, height, position, alt), featured image, and colour swatch images.
9. **Outputs**: nested JSON plus XLSX/CSV sheets: products, variants, images, reviews, review_stats, filters, product_filters, collections, sort_orders, colour_siblings.
10. **Local filter engine**: reproduces Algolia disjunctive faceting on the JSON. Tested against live Algolia and live website counts for every single filter value and for random multi-filter combinations.

## 3. Verification (multi-agent workflow)

Independent agents each try to find where the dataset is wrong or incomplete:
- Filter parity: live website URLs with filter params, compared with the local engine.
- PDP field accuracy: sampled products, every visible field.
- Reviews completeness: counts per product, sampled review content.
- Collection assignment: sub-collection pages and main order.
- Completeness critic: anything shown on the collection page or PDP that is not in the dataset.

Gaps found → fix → re-run → final report.
