# V7 / V8 product details refresh — verified draft QA

Verified in isolated Microsoft Edge / Playwright contexts on 2026-11-06 at **393×852**, **320×852**, and **1440×1000** for both unpublished Shopify product previews. All storefront requests identified as `CelesteQAbot`; every cart/checkout write was blocked locally. No orders, cart additions, subscription enrollment, or live publishing were performed.

## Final result

All requested lower-page conditions pass in both drafts:

- Four native disclosure rows start collapsed: Product Highlights; Curve-Hugging, UltraSculpt™ Fabric; Fit & Features; Fabric & Care. Opening one closes the previous row. All four highlight cards and each row's complete content remain available without height clipping.
- Mobile disclosures sit immediately after the actual purchase/size CTA. Desktop disclosures sit immediately before Shipping / Return Policy / Easy Payment. Resizing preserves one instance of the accordion.
- Our Offerings is absent. The old fabric block and original full-width details accordion are hidden, so the content is not duplicated.
- The fabric row shows all **five 24px icons**. The measured gap between the community content and Designed for heading is **16px**.
- Shipping says **Shipping to United States / Free standard shipping**, without the old New York location or $75 threshold. Easy Payment uses generic checkout-option text rather than the unrelated single-variant installment amount.
- Cross-sell stays in its own section. The measured gap from the preceding content to the first cross-sell tab is **24px on mobile** and **32px on desktop**. On desktop this is also exactly **32px from the last gallery image**.
- No horizontal page overflow at the tested widths. Desktop native gallery retains two columns.
- The approved price ladder remains **$64.95 / $114.95 / $159.95**.
- V8 tier changes and membership changes preserve the single accordion and its open state. Celeste Circle starts opted out.

## Verification record

The first functional pass retained 100 passing checks and exposed three CSS override problems. A focused follow-up confirmed all three corrections with 50 passing checks; its remaining six cross-sell-spacing failures were then resolved and verified in a final **6/6** boundary-only run. No unresolved findings remain for this scoped refresh. The existing sandboxed `serviceWorker` browser errors were unchanged; no new application error was observed.

Evidence is retained in the ignored directory `v8-shopify/qa/details-refresh/`:

- `before-results.json` — original lower-page order, dimensions and selectors.
- `after-results.json` — complete functional pass, including the initial CSS findings.
- `final-css-results.json` — fixes for source hiding, feature icons, spacing and responsive layout; its cross-sell findings are superseded by the next report.
- `final-boundary-results.json` — final six passing boundary measurements.
- `qa_details.py`, `qa_css_final.py`, `qa_boundary.py` — read-only, bot-labelled reproduction scripts.

Curated final screenshots:

- `final-v7-393-details-closed.png`
- `final-v7-393-fabric-open.png`
- `final-v8-393-details-closed.png`
- `final-v8-393-fabric-open.png`
- `final-v7-1440-cross-sell-boundary.png`
- `final-v8-1440-cross-sell-boundary.png`

Preview URLs and access keys remain in the ignored private access file. Automated browser checks did not validate actual checkout charging, fulfillment, or membership billing; those remain outside this draft visual refresh.
