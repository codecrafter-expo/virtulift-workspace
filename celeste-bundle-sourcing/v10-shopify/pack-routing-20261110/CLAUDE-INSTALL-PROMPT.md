# V10: preserve the live cart, fulfill each fixed pack as one item

Work in C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\pack-routing-20261110 or the extracted ZIP folder.

Read README.md, QA.md, SIZE-SPECIFIC-MAPPING.csv and the README files in staged/, staged-ui/ and staged-cart/ before editing. Use the existing implementation and source map. Do not rebuild the page or regenerate its photography.

## Required result

V10 is ALREADY LIVE at https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0 . Keep the current customer-facing cart appearance, including separate garment rows, but change the underlying purchase to one ordinary fixed supplier-pack variant at quantity 1:

- Buy 1 Get 1 Free: 2 physical pairs, one pack, $64.95.
- Buy 2 Get 2 Free: 4 physical pairs, one pack, $114.95.
- Buy 3 Get 3 Free: 6 physical pairs, one pack, $159.95.

No arbitrary colour customization or mixed-size packs. Do not create extra cart lines to mimic the visual rows. Do not use Shopify Bundles, Cart Transform expansion, or legacy component BOGO pricing on these pack products. Shopify hosted checkout and the order show one pack line with its contents; do not promise 2/4/6 native checkout rows without a separate supported checkout feature.

The merchant authorized a scoped live V10 installation earlier, and has now confirmed the original product/template are live. This ZIP is a handoff, not evidence of installation. Do not recreate, reassign or republish V10, and do not publish or switch to the entire draft theme. Use normal authorized access; do not bypass a tool/security denial.

## Phase 1 — verify the live baseline and back it up

1. Verify store 5k20rb-1r.myshopify.com and re-query the current MAIN theme. Last verified MAIN: 146022301747; draft: 147038044211.
2. Verify original V10 product 8057659490355 is ACTIVE, handle ultrasculpt-high-waisted-tummy-control-leggings-v10-0, template square-hero-v10. Keep its original 96 variants and historical-order references intact. V3, V7 and V8 remain unaffected.
3. Review live-cart-reference/live-inspection.json and all six live-cart-{393,1440}-tier-{1,2,3}.png screenshots. These are the actual current cart, not the new one-line implementation. The baseline has 2/4/6 actual component lines with totals $64.95/$114.95/$159.95.
4. Back up every current MAIN file the scoped patch will touch, including assets/sb-cart.js. Compare freshly fetched files with live-cart-reference/theme-source/ and live-cart-reference/admin-assets/. Incorporate any intervening changes. An old after/ folder must never overwrite newer live code blindly.
5. Reuse the three existing ordinary DRAFT pack products; do not duplicate them:
   - 8063828328499, ultrasculpt-v10-packs-2, 12 variants.
   - 8063827378227, ultrasculpt-v10-packs-4, 20 variants.
   - 8063827443763, ultrasculpt-v10-packs-6, 24 variants.
6. Read back all 56 SKU/child-ASIN/size/colour/price links against the CSV. These products have requiresComponents=false, tracked inventory, DENY and no fabricated stock.

## Phase 2 — connect exact supplier packs

1. Use Leafigure pocketed two-packs, CHRLEISURE four-packs and LZYVOO six-packs. The old plain-sided SINOPHANT two-pack is superseded. Every size needs its own exact child ASIN from SIZE-SPECIFIC-MAPPING.csv.
2. Find the exact three Shopify IDs in AutoDS Untracked Products. They were absent during the preparation run. Use supported product synchronization if needed; do not recreate products to force a match.
3. AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv is prepared, not imported. Its columns are ProductId,BuyId,Supplier,SupplierRegion,VariantSKU. Inspect current import defaults before connecting. Supplier is amazon, region us; BuyId is a size-specific child ASIN, not an example parent link.
4. Keep Price Monitoring, Stock Monitoring and Auto Order OFF. Do not purchase or contact support. Read back every saved connection and record exact Buy ID, literal supplier colour/size, supplier buy quantity 1, and automation settings after reload. An uploaded CSV alone is not proof of correct AutoDS routing.
5. Preserve the two-pack supplier sizes Small-Medium, Large-X-Large and XX-Large. Four-packs have Small through XX-Large; six-packs Small through 3X-Large. Do not invent XS/4XL availability or separate S/M choices for a combined supplier size. All garments in a pack use one size. Four/six suppliers expose no selectable length; do not offer unsupported 7/8/Full options.
6. Recheck destination availability and delivery. Rich Mix four-pack Large / B0HKMVL47L previously showed December 12–27 delivery, so withhold that selection or show an accurate promise if still delayed.

## Phase 3 — preserve the current cart with display-only garment rows

1. Keep the existing V10 offer selectors, preset layout, gallery, image swipes/arrows and main hero. Enable only the fixed supplier presets and literal fit options. Use the current cart photos in live-cart-reference/cart-images.json; do not substitute the PDP walking photo into the cart merely because the picker uses it.
2. The resolver adds exactly ONE pack variant at quantity 1. Persist _clx_pack_view with display contents for the renderer. Do not attach legacy _sb_* or _clx_v10_* discount/group attributes to these new pack lines.
3. Build the eight staged V10 UI assets on the fresh MAIN sources, then build staged-cart/build/assets/sb-cart.js. Together they form the nine-file scoped installation. Preserve shared sb-cart.css; do not rewrite global cart styles or cart markup for unrelated products.
4. The cart adapter recognizes only the exact three pack product IDs. It derives the 2/4/6 garment count from the product ID and converts _clx_pack_view into render-only child objects. The real Shopify cart data stays one parent line. Retain legacy component-cart behavior for existing V10 and other products.
5. Match the baseline: photos, “UltraSculpt Leggings” titles, colour/size/length text, alternating paid/FREE rows, free badge and dashed border, “Remove bundle” on every row, physical garment header count, savings banner, totals, upsell, free shipping and checkout button. Supplier fit/colour terms must remain accurate even when their wording differs from an old individual variant.
6. At the approved prices, paid rows allocate 6495 cents; 5748 + 5747 cents; or 5332 + 5332 + 5331 cents, with alternating free rows at zero. Actual server-side line prices are authoritative. Every display row must sum back to its real parent price; never apply the old BOGO discount a second time. Preserve existing reference-value presentation without inventing new prices.
7. Every visual remove action targets the real parent line key and removes the whole pack. Two different packs and unrelated products must remain independent. Quantity 2 means two packs, not one doubled garment order accidentally mapped to a single supplier pack; physical counts and display allocations must scale consistently.
8. The adapter must work after reload and on direct cart visits, not only after visiting V10. Malformed/missing display metadata must fall back to a usable real pack line, never hide an item or break removal. No additional /cart/add call may be made for display children.

## Phase 4 — activate only the complete, verified route

1. Existing pricing release v10-cart-20261110 targets the original individual V10 product. New ordinary pack variants already have whole-pack prices. Do not expand that component rule to the new packs or send its triggering attributes.
2. Review collection/discount eligibility. The new packs automatically joined 305504780339 (FreeItemCodeEligible); ensure a promotion cannot make an entire pack free. They did not join old B2G1 collection 300378325043 during readback. Recheck current state before activation.
3. Mark routes enabled/mapped only after exact AutoDS readback and legitimate inventory/availability verification. Do not fabricate stock or switch to CONTINUE. The provided configuration is deliberately disabled and is not deploy-ready as-is.
4. Make only the verified new pack products available on the required storefront sales channel. The original V10 product is already ACTIVE and correctly assigned; leave that status/template alone.
5. Install the fixed-pack UI route and cart adapter together using the combined nine-file allowlist. Do not push the whole draft theme, settings_data.json, unrelated templates, shared CSS, V7/V8 or a stale full theme. Keep a coherent rollback of both the route and the renderer.

## Phase 5 — QA, rollback and handoff

1. Run python validate_handoff.py, the staged resolver/cart tests, staged-cart tests, build validation and JavaScript syntax checks. Current local baseline is 21 resolver + 11 cart + 15 adapter tests (47); all 56 configuration routes were exercised through persisted display metadata, including quantity 2. Re-run after changes.
2. Every automated Celeste storefront request must identify itself as CelesteQAbot. Use isolated QA carts; do not clear or alter the owner's active cart. Never place an order or charge a payment for this check.
3. At 393px and 1440px, compare all three offers to the provided current-live screenshots. Also check 320px, 375px and 430px for clipping. The new customer-facing cart should retain the baseline appearance while /cart.js contains exactly one correct pack variant at quantity 1 for a single purchase.
4. Exercise all 12 presets and all supported sizes, unavailable combinations, tier changes, duplicate clicks, reload/direct cart visits, two separate packs, quantity 2, an unrelated item, parent-key removal and checkout handoff. Verify totals $64.95/$114.95/$159.95, correct literal contents and no doubled discount or extra component lines.
5. Confirm hosted checkout receives one pack line with descriptive contents. Storefront cart QA does not prove AutoDS order ingestion; report that separately and do not claim an order was fulfilled or placed.
6. If routing, price or presentation checks fail, restore the backed-up live route and renderer together. Do not leave the pack adder active with a mismatched cart renderer. Do not undo unrelated live changes.
7. Secret-scan the final file set, commit and push the scoped project changes according to workspace AGENTS.md. Exclude credentials, tokens, environment files and private customer/cart data.

Deliver the existing live URL, final mapping workbook/CSV, exact installed files, before/after mobile and desktop screenshots, /cart.js evidence of one pack item, AutoDS connection readback, rollback location and any remaining limitations. Distinguish staged, deployed, cart-tested and supplier-connected results.

