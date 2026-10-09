# Everyday Scrunch Legging — product-specific audit, 2026-10-09

Product **7989623783475**, order **#1167**, three unfulfilled lines. No AutoDS mappings or statuses were changed in this audit. No purchases or support messages were sent.

## Fresh original-catalog evidence

Shopify Admin read on October 9 returned **200 actual variants**, `hasNextPage: false`, with 22 color options, XS–XL, and 7/8 / Full Length options. The combinations are sparse: June Bug, Blackberry Cordial, Iceberg Green, and Falling Gray Purple have 5 variants each; the other 18 colors have 10 each. Do not generate an assumed 220-row Cartesian product.

Saved raw product data: `everyday-original-catalog-oct09.json`.

The original description specifically promises **side pockets**, high waist, V-shaped waistband, no front seam, butt lift, and 68% nylon / 32% elastane. The supplied body chart for M is US 8–10, waist 28.5–30.5 inches, hips 38–40 inches. The product chart only shows a default 25-inch inseam and does not distinguish Full Length from 7/8, so it is insufficient to establish the ordered Full Length inseam.

| Order variant | Shopify variant ID | Catalog row (1-based) | Existing supplier candidate | Decision |
|---|---|---:|---|---|
| Hot Fudge / Full Length / M | 44938469572659 | 28 | [B0HHGV4CZC](https://www.amazon.com/dp/B0HHGV4CZC) | Not approved as a pocket match. Root's fresh Amazon color tile confirms BumpGlow Mocha Brown Medium $13.99, only 2 left. This family does not state pockets; fit and Full Length remain unverified. |
| Vallarta Blue / Full Length / M | 44938472030259 | 103 | [B0FX2MPYC2](https://www.amazon.com/dp/B0FX2MPYC2) | Reject under current $15 ceiling: root live verified Heathyoga Horizon Blue Medium **$22.99**, in stock, Amazon shipped. High waist, V-seam, scrunch and two side pockets; 77% polyester / 23% spandex. Color/Full Length/fit equivalence is not established. |
| Pink Power / Full Length / M | 44938472357939 | 113 | [B0FWQZQCJN](https://www.amazon.com/dp/B0FWQZQCJN) | Not approved as a pocket match. Root live verified BumpGlow Rose Red Medium **$13.99**, in stock, Amazon shipped, 90% nylon / 10% elastane, no pockets stated. Page flags **Frequently returned item**. |

## Catalog and supplier gaps

- A first-100-only importer would omit both ordered Vallarta Blue row 103 and Pink Power row 113. This is a confirmed catalog-position problem, though this audit did not inspect this product's current AutoDS loaded variant count.
- Root's fresh BumpGlow inspection confirms **8 colors and only S–XL**, no XS. It establishes scrunch construction but does not establish the required pockets, matched Full Length, or body-chart compatibility. Do not assume its letter M means the same measurements. The return warning reinforces the need for fit verification; it is not a measured return rate.
- No complete, verified source mapping for the 200 rows was established. One historical sub-$15 offer does not qualify the entire catalog or make the order ready.
- The BumpGlow candidates are unsuitable as verified pocket matches on the available evidence, and the closer-feature Heathyoga candidate exceeds $15. No approved complete map results from these checks. Do not replace teal with navy or fill XS from S solely to enable Connect.

## Access checks

Exact-ASIN web searches returned no results. Direct Amazon web opens for all three ASINs returned cache-miss errors. One independent Amazon browser-tab creation timed out after 20 seconds; it was not repeatedly retried and no root-owned browser tabs were touched. Targeted BumpGlow searches returned irrelevant results, which were not treated as supplier evidence.

Root subsequently obtained the live Amazon observations recorded in the table above. Root also observed Heathyoga Large child **B0FX2Q4Q8S** in the size picker, but its price was not checked; do not infer it shares Medium's price or qualifies under $15. AutoDS exposure of all 200 exact Shopify IDs and a complete compliant supplier map remain unresolved.
