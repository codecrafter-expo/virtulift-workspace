# Finish V10 fixed supplier-pack routing

Work in:
`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\pack-routing-20261110`

Read README.md, SIZE-SPECIFIC-MAPPING.csv, staged/README.md and staged-ui/README.md first. This is an existing reviewed implementation and source map. Do not rebuild the product page or regenerate its photography.

## Objective and authorization

The merchant chose **fixed supplier packs only, always one Shopify/AutoDS line per selected pack**. No individual-color customization or mixed sizes. Preserve the current V10 visual layout and main hero gallery. Prices remain:
- Buy 1 Get 1 Free: 2 physical pairs, ONE pack unit, $64.95.
- Buy 2 Get 2 Free: 4 physical pairs, ONE pack unit, $114.95.
- Buy 3 Get 3 Free: 6 physical pairs, ONE pack unit, $159.95.

The merchant previously authorized copying only V10 files into the live theme, assigning/publishing the V10 product, and activating its isolated pricing rule. Do not publish the entire draft theme. Use your normal authorized Shopify deployment access or Shopify Admin; do not bypass a denied tool/security control. Complete reversible preparation and checks autonomously.

## Phase 1 — current-state verification and backup

1. Verify store `5k20rb-1r.myshopify.com`. Last verified MAIN theme: 146022301747; draft: 147038044211. Re-query theme roles.
2. Original live V10 product is 8057659490355, handle `ultrasculpt-high-waisted-tummy-control-leggings-v10-0`, template `square-hero-v10`. Do not replace its existing 96 variants or any historical-order variants.
3. Three new ordinary pack products already exist as DRAFT:
   - 2 pairs: 8063828328499, handle `ultrasculpt-v10-packs-2`, 12 variants.
   - 4 pairs: 8063827378227, handle `ultrasculpt-v10-packs-4`, 20 variants.
   - 6 pairs: 8063827443763, handle `ultrasculpt-v10-packs-6`, 24 variants.
4. Read back all SKU/ASIN/size/color metadata and compare all 56 rows with the mapping CSV. Do not create duplicate pack products. Existing products use `requiresComponents=false`, tracked stock, DENY, no fabricated quantity.
5. Back up every live file that the scoped manifest would overwrite. Compare current files against the local source to incorporate intervening changes. Existing `after/` is the source snapshot, not permission to overwrite unrelated newer edits.

## Phase 2 — connect the exact supplier packs

1. Sources are Leafigure pocketed two-packs, CHRLEISURE four-packs, and LZYVOO six-packs. SINOPHANT two-pack is superseded. Use exact child ASINs per size, not the example link for every size.
2. AutoDS Untracked Products did not show V10 during the previous check. Refresh/sync through supported UI and confirm exact Shopify product IDs. Do not delete or recreate existing V10.
3. Use `AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv` only after sync and monitoring defaults are verified. Its headers match the observed AutoDS dialog: ProductId, BuyId, Supplier, SupplierRegion, VariantSKU. Supplier=amazon, region=us. This file has not been imported.
4. Connect only the new pack variants; keep Stock Monitoring, Price Monitoring and Auto Order OFF. Save, reload, and independently verify all 56 mappings. Do not place supplier orders or contact AutoDS support.
5. Each Shopify quantity 1 is a complete supplier pack; supplier buy quantity is also 1. Do not use native Shopify component bundles.

## Phase 3 — fixed-pack UI and correct fit

1. Use the staged-ui picker/cart and pure resolver. Preserve the existing offer toggle, four preset buttons, pair photo previews, image arrows/swipes, and main gallery.
2. Disable individual color swapping. Show fixed contents using literal supplier color names; existing Celeste color names serve only as explicit photo aliases. Review photographic/product claims against the suppliers before launch.
3. The two-pack has Small-Medium / Large-X-Large / XX-Large, Regular ankle-length only. Never split combined sizes into physically distinct S or M variants.
4. Four-pack sizes S through 2XL; six-pack sizes S through 3XL. Hide unsupported XS/4XL and length selectors. All pieces share the chosen pack size. Do not invent a Full Length/7/8 source variation.
5. Rich Mix four-pack Large (B0HKMVL47L) had December delivery. Refresh actual destination-compatible timing or withhold this variant. Do not use the short generic delivery ETA for an unavailable/delayed pack.

## Phase 4 — pricing and cart

1. New pack variants already carry final whole-pack prices. Do not send old V10 component discount attributes (`_clx_v10_bundle`, `_clx_v10_tier`, `_clx_v10_slot`, `_sb_*`) or apply BOGO a second time.
2. The existing V10 pricing Function was released as `v10-cart-20261110` and targets original product 8057659490355. Do not redeploy the whole app or alter unrelated Function branches.
3. Confirm pack products cannot receive legacy B2G1 or free-item codes. They currently auto-join collection **305504780339, Free Item Code - Eligible (internal)**. Inspect the code and apply a pack-specific exclusion if needed, preserving all other product behavior.
4. Set each resolver row `mappedToAutoDS:true` only after actual connection readback. Confirm ordinary pack variant IDs, inventory/availability, shipping profile, final catalog prices, discount isolation. Then enable the catalog. Do not install disabled configuration on live V10: it intentionally blocks checkout.
5. The staged cart preflights Shopify variant availability/price and verifies the resulting cart. Test duplicate clicks, lost responses, wrong totals, unrelated cart preservation, removal and checkout. Retain safe rollback for this attempt only.

## Phase 5 — deploy and verify

1. Use staged-ui/build_staged_ui.py with the completed config to generate scoped assets. Read the resulting manifest; push only listed V10 files and necessary new assets to the existing live theme through authorized access. Do not publish the draft theme or upload settings_data.json/theme.liquid/global CSS wholesale.
2. Keep V3, V7, V8 and the main V10 gallery unchanged. Do not activate new pack products until real stock, mappings, content, pricing and cart tests are ready. Publish only the required pack product/channel availability; preserve original V10 handle/template.
3. Run Node resolver and cart tests. Test live cart/checkout totals for all 12 presets across supported sizes. Confirm one variant, quantity1, correct full-pack price and contents. Verify long labels at 320/375/393/430px and desktop.
4. Every scripted Celeste request must be tagged CelesteQAbot. Do not create/pay a real order to test without a separate purchase instruction. A cart result proves cart behavior, not AutoDS order ingestion; state that distinction.
5. Commit only scoped code/artifacts after a secret scan, push to the current upstream, and report actual files deployed, pack products activated, mapping counts, QA results and any remaining gap.

Deliver: live V10 URL, exact AutoDS mapping workbook, verified one-line cart screenshots for 2/4/6 packs, rollback paths and concise completion report. Never claim AutoDS is connected based solely on metafields or a CSV.
