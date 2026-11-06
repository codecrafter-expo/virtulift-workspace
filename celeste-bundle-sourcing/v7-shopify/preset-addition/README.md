# V7 premade colour bundles

Added November 6, 2026 to the existing unpublished theme `147038044211` and V7 product `8055876124723`. V8 and the live theme are outside this change.

## Customer experience

- Four premade choices per offer, placed immediately after the colour instruction box and before the existing pair cards.
- Each choice shows its name, one swatch per garment, and the complete colour composition. Repeated colours include their quantities.
- Choosing a preset updates the original pair images and colour swatches. Customers can still change any individual colour.
- Changing an offer preserves existing pair choices. Changing a colour clears the preset selection unless the resulting colours match another preset.
- The original shared size/length controls, manual cards, offer prices, gallery, delivery, and product accordions are preserved. Prices remain $64.95 / $114.95 / $159.95.
- No new cart submission, AutoDS integration, subscription handling, or publication is part of this change. The pre-existing draft checkout behaviour remains in place.

## Supplier handoff

Start with `V7-BUNDLE-SUPPLIER-MAP.xlsx`, then read `SUPPLIER-MAP.md`. The workbook includes 12 compositions, 54 size-specific supplier child IDs, a 192-row review of store size/length combinations, Shopify variant IDs for each pair slot, and individual fallback candidates. CSV copies are included.

These are sourcing candidates, not approved AutoDS fulfillment mappings. The supplied two-pack is a plain-sided Basics model while the page shows pocket leggings; the four/six packs are different brands. Size, length, shade and construction equivalence require approval. Missing variants and the missing Wine/Burgundy single fallback are marked explicitly. Never map one whole supplier pack to each individual paid/free pair line.

## Implementation and rollback

UI source: `../src/clx-v7-presets.js` and `.css`. Composition data: `presets.json`. The V7 builder embeds that data and adds the existing picker bridge; no global colour-picker replacement.

Deployed files:

1. `assets/clx-v7-presets.css`
2. `assets/clx-v7-presets.js`
3. `assets/clx-v7-offers.js`
4. `snippets/clx-v7-source-part-2.liquid`
5. `sections/clx-square-pdp-v7.liquid`

`before/` contains frozen pre-change copies. To roll back, restore the three existing deployed files from those copies; the new assets become unused. Restore the local source/build copies too if rebuilding.

Run `python celeste-bundle-sourcing/v7-shopify/build.py` to rebuild and `python celeste-bundle-sourcing/v7-shopify/preset-addition/build_mapping.py` to rebuild the handoff workbook.

## Verification

`qa_presets.py` runs bot-labelled, read-only Playwright checks. It aborts cart/checkout writes and never clicks the purchase button. The preview URL is read from ignored `access.private.json`.

`qa-summary.json` records checks for all 12 preset compositions, preservation of selected size/length, individual colour changes, tier switching, placement, original accordions, and 320/393/1440px layouts. Screenshots remain in ignored `qa/`.

`deployment-verification.json` records remote/local MD5 parity and preservation of the four V8 assets/templates checked. The shared theme remains unpublished.
