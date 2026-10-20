# SINOPHANT mapping — completion audit

Checked 20 October 2026. Final Shopify API comparison: **04:28 EDT / 08:28 UTC**.

**Catalog resync is complete. Supplier mapping is not complete: 0 of 96 mappings saved.**

**Latest supplier follow-up:** all three new Amazon links checked. Six exact pocketed backup children verified, providing **12 provisional row candidates** for Hot Fudge, Volcanic Ash and Grass Grey Green at 3XL/4XL. **8 rows remain without a proposed backup: Carbon and Evening Red.** None of the backup shade/fit decisions is approved. [Detailed assessment](additional-suppliers/assessment.md).

## Completed

- Ran the store-wide AutoDS Resync Store after the merchant explicitly approved it.
- Verified Amazon US Stock Monitoring and Price Monitoring OFF before resync, before the connection preview, and at the end of the audit.
- Located the exact Shopify product 8021469331507 in AutoDS, with all 96 untracked variations.
- Preserved all Shopify variant IDs, SKUs, prices and inventory settings in a baseline.
- Re-read Shopify after the resync: all 96 variant records were unchanged across the compared fields. Product title, handle, status and vendor were also unchanged.
- Built a complete review matrix for six colors, two lengths and eight sizes. Both storefront lengths use the requested supplier Full Length rule.
- Checked supplier children and size charts, compared source photographs, and recorded missing combinations instead of substituting another color, Capri length or smaller size.
- Prepared an AutoDS support question about monitoring; it has not been sent.
- Inspected the merchant's additional Bluemaple backup. Its tested 3XL/4XL paths resolved to Black / No Pocket, and returning to Two Pocket reset the tested 3XL selection to Small–Medium. No compatible missing color/size children were verified, so it closed 0 of the 20 nominal coverage gaps. [Backup assessment](backup-assessment.md).
- Recorded the merchant's explicit instruction: no messages to support until told to send one. The draft is not scheduled and remains unsent.
- Checked new SINOPHANT B0DYMNMWCS, Walifrey B0C6Q2LBR9 and Leafigure B0F5H281D9. Followed a visible related-product link to a separate pocketed Walifrey listing.
- Verified Walifrey Brown/Grey and Leafigure Armygreen in both plus sizes; preserved six exact selected-child receipts and source photos. Excluded observations where Amazon reset to a smaller size.
- Rechecked Amazon US monitoring defaults after this supplier-only follow-up: both remain OFF. No new Shopify verification or live mapping was performed.

## What prevents the final connection

1. **Supply coverage:** primary SINOPHANT exposes only Black at 3XL/4XL, leaving 20 primary gaps. The new suppliers provide provisional candidates for 12 rows. Carbon and Evening Red account for the remaining 8 rows without a proposed backup. All color and fit approvals remain outstanding; no gap is counted as an approved or saved mapping.
2. **Sizing:** storefront XS–4XL cannot be equated mechanically with supplier S–M, L–XL, XXL, 3XL and 4XL. Storefront M, L, XL and 2XL conflict with their nominal supplier bands. The storefront has no 3XL/4XL measurement guidance. Using closer body measurements also moves storefront 2XL toward supplier 3XL, introducing further nonblack supply gaps.
3. **Colors:** Brown and Army Green are plausible candidates for Hot Fudge and Grass Grey Green. Carbon/Grey, Volcanic Ash/Heather Grey and Evening Red/Plum Purple have visible differences. Bright Red was rejected for Evening Red; Navy was not an exact Carbon match. None of the renamed colors has been approved as an exact match.
4. **Monitoring:** supplier defaults are OFF, but the current connection form has no pre-save product switches. The saved 19 October receipt records a prior import enabling monitoring despite those defaults. Connecting now and switching monitoring off afterwards would not satisfy the merchant's instruction.

## Recommended decisions and next sequence

1. Review the six verified backup children and their shade/fit differences. Resolve Carbon and Evening Red supply, plus the existing size-chart mismatch. Walifrey Grey is proposed only for Volcanic Ash and is visibly lighter; it must not silently replace both distinct grey colors. Full-length pocketed source verification is complete for the six children, not for all missing combinations.
2. Resolve the monitoring behavior before final Connect using available settings and documentation. Support outreach is prohibited until the merchant explicitly instructs it; the [prepared support request](support-request-DRAFT.md) remains unsent.
3. Build the final approved row-by-row mapping with exact child ASINs and measurement-based fit decisions. Recheck selected Amazon and AutoDS child details before saving.
4. Reverify monitoring OFF, connect only when its pre-connection state is assured, reopen the saved AutoDS product, and check every Buy Variant ID.
5. Compare Shopify again against the saved baseline. Verify price, quantity, tracking flags and inventory policy, not just the visible price.

## Evidence and limits

- [Interactive review](index.html) · [96-row CSV](variant-matrix-REVIEW-ONLY.csv)
- [Shopify verification receipt](verification-receipt.json)
- [AutoDS 96-variant screenshot](autods-target-96.png)
- [Final monitoring switches](monitoring-final.png)
- Prior behavior: `../autods-repair-2026-10-19/everyday-connected-2026-10-19.json`.
- Official documentation: [Untracked connections](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation) and [monitoring settings](https://help.autods.com/en/articles/12699906-product-monitoring-configure-price-and-stock-updates-preferences).
- The before/after Shopify check covers this product and its 96 variants, not every product affected by the store-wide resync.
- No order was placed, no supplier mapping was saved, and no storefront edits were submitted.
- Local HTML opening was blocked by the browser's file-URL policy. The report is available as a local file; static links and matrix integrity are checked separately. No claim of browser rendering QA is made.
- Repository policy excludes raster photographs and screenshots. These remain in this local evidence folder. The versioned image-source manifest and `build_review.py` can redownload the comparison photographs; live AutoDS screenshots are local receipts, not included in the Git backup.
