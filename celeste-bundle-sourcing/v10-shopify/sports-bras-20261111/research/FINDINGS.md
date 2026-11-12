# Amazon sports-bra supplier verification

Primary source: https://www.amazon.com/dp/B0DNPYC8CZ?th=1&psc=1

Captured 2026-11-12 UTC (2026-11-11 evening America/New_York).

## Verified catalog

- Brand: Nikuja. Parent ASIN: `B0DNM18X26`.
- Exactly **13 fixed three-bra colour packs**, each with **Small, Medium, Large, X-Large**: **52 child ASINs**.
- Current Amazon `dimensionValuesDisplayData` matches existing Shopify reference product `7983587131443` for every child ASIN, colour pack and size. No missing/new variants or mismatches.
- Each pack has a primary `MAIN` hero image in Amazon `ImageBlockBTF.colorImages`; all 13 are saved in `supplier-evidence.json` and `supplier-variants.csv`.
- Black+white+blue Medium is `B0DNPYC8CZ`. Its primary hero is https://m.media-amazon.com/images/I/71ctU+ialXL._AC_SL1500_.jpg, matching the user's supplied blue/black/white composition.

## Exact supplier pack names

1. Black+black+black
2. Black+blue+green
3. Black+grey+colony Blue
4. Black+grey+dark Blue
5. Black+grey+plum Red
6. Black+grey+quetzal Green
7. Black+light Grey+brown
8. Black+white+blue
9. Black+white+green
10. Black+white+grey
11. Light Grey+brown+colony Blue
12. Red+grey+quetzal Green
13. White+blue+green

Use the exact pack plus size to resolve a child ASIN. Do not construct arbitrary individual-colour combinations or treat differently named blues/greens as interchangeable.

## Price and availability limits

- Directly observed on the selected `B0DNPYC8CZ` page: **In Stock**, **$19.79 for three bras** ($6.60/count), displayed List Price **$29.99**.
- Only this selected child's price and stock were directly verified. Other variants are verified members of the current Amazon variation catalog, but their individual buyability/stock/price is **not verified**. Listing membership must not be represented as all 52 being in stock.
- Amazon prices and availability can change; verify again at fulfillment time.
- Supplier $29.99 list price is evidence about Amazon's display, not support for a $69.99 historical retail selling-price claim on Celeste.

## Size chart supplied by user

| Supplier size | Bra sizes |
|---|---|
| Small | 30C / 30D / 30DD / 32A / 32B / 32C / 32D |
| Medium | 32DD / 34A / 34B / 34C / 34D / 34DD / 36A |
| Large | 36B / 36C / 36D / 36DD / 38A / 38B / 38C |
| X-Large | 38D / 38DD / 40A / 40B / 40C / 40D / 42A |

The supplied chart advises measuring underbust if unsure. It does not provide numeric measurement ranges; do not invent inch/cm bands.

## Evidence files

- `supplier-evidence.json`: parsed current primary catalog, all 52 ASINs, exact packs/sizes and 13 hero-image URLs.
- `supplier-variants.csv`: one row per exact pack/size/child ASIN, supplier URL and hero URL, explicit stock verification scope.
- `reference-comparison.json`: zero-difference comparison to Shopify reference.
- `amazon-pdp-browser.json`: full captured browser DOM and relevant inline scripts; raw evidence only, do not serve to customers or include in a public asset bundle.

No supplier purchase, cart addition, Shopify update or storefront request was performed for this research.
