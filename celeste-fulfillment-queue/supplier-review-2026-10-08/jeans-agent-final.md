# Washed Baggy Wide-Leg Jean — dedicated supplier audit

Checked 2026-10-09. Product 7988997095475; order #1171; variant 44935872512051, Mayan Blue Denim / Tall / XL, quantity 1.

**No qualifying Amazon supplier under $15 verified. No mapping saved.** This is a sourcing and fit gap, not evidence that manually changing the order status would make it ready.

## Original requirements verified live

Read-only Shopify Admin query confirmed 297 variants, 11 colors, and Extra Petite/Petite/Regular/Tall/Extra Tall length options. Exact ordered variant and full original chart are preserved in `jeans-original-oct09.json`.

- Tall XL: body waist 34–36.5 inches; hips 43.5–46 inches; US 16.
- Tall inseam **31.5 inches**, XL outseam **43.5 inches**. Extra Tall is 33.5-inch inseam and must not be substituted merely because it is called tall.
- High-waisted, baggy wide leg, washed denim appearance, side and back pockets, flat elastic pull-on waistband without zipper.
- Stretch knit denim: 59% cotton, 30% polyester, 11% elastane; four-way stretch. Ordinary rigid button-fly jeans are not equivalent construction.
- Ordered SKU: `hl-halaramagic-high-waisted-multiple-pockets-wide-leg-washed-stretchy-knit-casual-jeans-mayan-blue-denim-tall-xl`.
- Original image: https://cdn.shopify.com/s/files/1/0670/5181/4963/files/615472642871.png?v=1790655253

## Supplier evidence

The existing Amazon ASIN [B0H8728DN7](https://www.amazon.com/dp/B0H8728DN7) is Zylioo Tall Baggy Jeans, Classic Medium Wash, X-Large Tall. The earlier local browser observation in `supplier-live-observations.json` showed $55.99, Amazon shipped, in stock, and 32/34-inch length family. That price is **historical, not refreshed this audit**, and $40.99 over the current product ceiling. Its precise waist/hip fit, fabric and waistband still need comparison before approval at any higher ceiling.

Focused web searches for Amazon tall/wide-leg/pull-on denim at $9.99–$14.99 returned unrelated, stale search pages rather than a purchasable exact child listing. These search results do not verify stock, Tall XL fit or current price. An independent in-app Amazon search-tab creation timed out while attaching; root AutoDS/supplier tabs were not touched. No arbitrary cheap pants were proposed as a verified match.

## Remaining work

1. Find a live Amazon child listing with roughly 31.5–32-inch inseam, the required XL body fit, blue washed appearance and baggy pull-on stretch construction, priced at most $15.
2. Verify its selected size/color, stock, shipping and ASIN directly on the supplier page before linking.
3. Resolve full-catalog connection coverage separately: 297 Shopify variants cannot be claimed mapped from a single order source or a 100-row form.

Do not substitute regular-length jeans, rigid button-fly jeans, or an unverified XL label simply to enable auto-order eligibility. No purchases, support messages, AutoDS changes or storefront writes were performed.
