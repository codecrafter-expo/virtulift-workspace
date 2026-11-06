# V7 preset QA — November 6, 2026

Read-only verification passed on the Shopify draft preview. All twelve presets updated the expected original pair colours. Manual swatches remained editable, changing offers preserved custom choices, and native size/length selections survived every preset change.

The component is immediately after the instruction box and before the pair cards. Equal-width two-column preset choices fit at 320px, 393px and 1440px without horizontal overflow. Mobile and desktop screenshots were visually reviewed. The original four product-details accordions remain present.

Both generated JavaScript assets passed `node --check`. All five uploaded V7 files match local MD5 checksums. Four V8 files match the pre-change remote hashes. Shopify reports the shared theme as UNPUBLISHED.

No add-to-cart or checkout action was performed. One existing background `cart/update.js` request was blocked by the test guard. Browser errors were limited to sandboxed third-party iframe service-worker access; no preset JavaScript error was observed. This verifies the draft UI, not production pricing or automatic fulfillment.

Full machine-readable checks: `qa-summary.json`. Upload verification: `deployment-verification.json`. Supplier limitations: `SUPPLIER-MAP.md` and the workbook's Read Me / Size Review tabs.
