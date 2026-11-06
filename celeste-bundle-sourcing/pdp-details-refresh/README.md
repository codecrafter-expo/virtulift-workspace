# V7 / V8 product-details refresh

Applied only to shared unpublished theme `147038044211`, for the existing V7 and V8 draft products. Source snapshots and remote checksums are in `before/`. No live theme, product media, variant, fulfillment, shipping-rate configuration or checkout changes are made.

The owner requested replacing Our Offerings with the four existing product-details rows, putting them directly below the mobile purchase button and above shipping/returns/payment on desktop, correcting shipping copy, and adding space before cross-sell.

## Implementation

- `transform.py` runs from both version builders. It removes the old offering blocks and cards, makes the service block say Shipping to United States / Free standard shipping, and removes the inherited installment form that incorrectly priced the bundle using a single variant. Payment options remain available at checkout; accepted-payment icons are preserved.
- Each version receives its own details assets and parity snippet. The parity copy skips only the older DOM relocation/order routine on V7/V8, so cross-sell stays in its original section rather than jumping below the mobile CTA. Header, size chart and other behavior remain inherited.
- `clx-details.js` reuses the native four-tab content in accessible native `details` elements. All start collapsed; opening another closes the prior row. It keeps the complete fabric feature list, community copy and Designed for text in the second row, eliminating the standalone duplicate and product-ID label.
- The existing custom element stays in its original hidden source section; it is not moved or rebound. The visible wrapper survives V8 pack rerenders and breakpoint changes. Source blocks hide only once the replacement is complete and successfully placed.
- On mobile the accordion directly follows the actual purchase CTA. V8's optional Celeste Circle card follows the accordion, remains unchecked by default, and retains its trial disclosure. Desktop places the accordion directly before the service block.
- `clx-details.css` scopes rows, plus/minus icons, expanded photo cards and text to these drafts. All five native fabric icons remain visible on mobile. Community / Designed for spacing is 16px.
- Cross-sell receives 32px top padding on desktop and 24px on mobile. The accordion source settings start closed and omit the redundant Product Details heading.

## Rebuild and deployment

Run `python celeste-bundle-sourcing/v7-shopify/build.py` and `python celeste-bundle-sourcing/v8-shopify/build.py`. Version manifests include generated assets. Upload only changed V7/V8 filenames to the shared draft theme. Do not modify the global `hl-pdp-parity` or native accordion block.

Product-detail content and historical customer counts are preserved from the existing store. This change does not independently validate those claims. Actual checkout, membership billing and exact supplier mappings remain outside this presentation update.

QA uses CelesteQAbot, separate preview browser contexts, and blocks cart/checkout writes. Use exact product preview URLs: extra query parameters were observed to resolve to the wrong draft product during inspection.
