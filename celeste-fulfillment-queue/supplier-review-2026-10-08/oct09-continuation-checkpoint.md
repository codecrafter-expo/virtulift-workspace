# October 9 continuation checkpoint

No new order eligibility was established and no purchase was submitted.

## Live state before browser failure

- AutoDS Orders page: 129 entries, with the same unresolved rows visible. All five products named in the latest request still have unresolved order lines.
- High-Rise Pocket order #1189 variant44945502535731 remains Unmonitored with B0CBT9R4FM. Earlier100 saved product mappings do not cover this variant.
- Scrunch original7988997128243 is again on Untracked, displaying100 variants. Prior five UI selections are not a saved connection and must not be counted as current completed mappings.
- DLOODA B0H537LK4N selected Black Medium rechecked $11.99 and In Stock on Amazon. Pocket/V-back substitute; actual scrunch seam is not established.
- Shopify Admin API freshly confirmed original44935878770739 Black / 7/8 Length / M and SKU used in scrunch-black-m-csv-pilot.csv.

## Supported CSV investigation, not a completed import

Official AutoDS documentation currently describes ProductId, BuyId, Supplier, SupplierRegion and VariantSKU for multi-variant connections:
https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation

Live example template confirmed amazon/us lowercase. A one-row pilot file was prepared for original7988997128243 Black7/8M, supplierB0H537LK4N. Prior support said partial CSV cannot provide FBA eligibility; this pilot would test behavior, not assume that restriction is resolved. No claim that omitted variants can be left unmapped or safely auto-matched.

The AutoDS tab crashed during the supported filechooser flow before Add/import submission. Upload selection completion was not confirmed. Browser URL policy then blocked access/navigation from the generated data-URL crash page. The separate Orders tab also timed out on a Details action. User was asked to reopen/reload the normal AutoDS page. Do not bypass the browser restriction or count this as a saved supplier mapping.

## Independent research

- old-training-order-plan.md and old-training-catalog-read.json: fresh105 Training variants versus200 Lift variants, both exceeding known100-row UI limit. POWERASIA historical14.99 sources advertise mid-low waist and do not establish pockets.
- tops-oct09-leads.md: no new verified under15 full-color/size family. Oversized T-shirt leads are not equivalent to the fitted ribbed off-shoulder product; XS ruched coverage unresolved.

Resume only from fresh UI. Verify actual order-level Send To Auto Order availability after any save. Do not delete omitted variants or submit purchases.
