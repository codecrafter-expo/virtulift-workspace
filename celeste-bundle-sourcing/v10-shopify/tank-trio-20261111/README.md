# Matching three-tank cart offer — draft review

## Scope and current status

The rejected cart-total redesign was browser-only; it was never installed in Shopify. The current Total row, savings row, repeated total in the CHECKOUT button, and footer styling remain unchanged. The previous research package is marked CANCELLED.

This package updates only the matching-tank card and its bundle handling in unpublished theme **147176914995**, `V10 Cart $0.00 Preview - Nov 10`. It starts from the freshly fetched live cart assets, not an older mockup. Live theme **146022301747** is not modified. V7/V8/PDP templates are not modified.

[Open the draft product](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995). Select a leggings offer, colours and size, add the leggings, then scroll the cart to **MATCH YOUR LEGGINGS**.

The tank card is interactive for size selection. Its Add action is deliberately guarded in this draft because the dedicated tank product remains unpublished and the new Shopify pricing Function is staged locally, not activated. It does not send a tank add request or pretend that checkout has applied the new promotion.

## Customer experience

- **BUY 1, GET 2 FREE:** three tanks for **$39.95**; **$69.99** is the supplied bundle comparison, shown once for the offer.
- The lead photo and colour match the first leggings colour when that tank exists.
- Two leggings: tanks use first colour, second colour, first colour again, per the user's choice.
- Four/six leggings: tanks use the first three leggings slots in customer-facing order.
- One inline size selector applies to all three tanks. The leggings size is preselected only when all three variants are available. Customers can then use one Add action.
- Tank sizes are XS–XL. Unsupported leggings sizes are not silently converted.
- All three tank colours are shown below the promotion for clarity. A missing exact colour uses only the explicit coordinating mappings: Hot Fudge → Dawn Brown and Volcanic Ash → Blue Flower Gray. The actual tank colour names are shown; they are not represented as exact matches.
- Dawn Brown currently has no M variant. Unavailable combinations disable that size.

## Files and Shopify changes

- `before/`: current live JS/CSS/section captured before this work. Draft files had identical checksums before the edit, so these are also its rollback copies.
- `after/`: three updated theme files and one new draft configuration snippet.
- `build_preview.py`: reproducibly builds the preview snippet from catalog snapshots; always sets `checkoutReady:false`.
- `qa_preview.py`: isolated CelesteQAbot mobile visual and size/guard validation; clears its own cart; never orders.
- `checkout/`: isolated server discount implementation, tests, fulfillment mapping and deployment sequence.
- `tank-catalog.json`: existing tank catalog. Product **7847446249523** stays $19.95/$23.95.
- `draft-clone.json`: newly created DRAFT product **8065696399411**, handle `ultrasculpt-twist-tank-cart-trio-draft`, with 99 variants at $39.95 and no unit compare-at price. No product publication or inventory-policy update occurred.

The clone is needed because a discount cannot increase a $19.95 unit to the $39.95 paid unit requested here. Two clone units receive a real server-side 100% discount only when the exact validated three-unit group is present. Actual Shopify final prices remain authoritative.

## Completed verification

- Draft mobile browser checks passed at 393×852 and 430×932: no horizontal overflow, separated price/size placement, first-colour image, shared size change, unavailable Medium disabled, original $114.95 total and CHECKOUT · $114.95 preserved. The preview Add guard sent zero POST requests. The isolated leggings cart was cleared successfully.
- 21 frontend behaviour tests passed, including colour ordering/repetition, availability, one-request add, complete-trio removal, invalid/partial add rollback and checkout blocking when rollback cannot be confirmed. These transaction tests use local fixtures, not a released Shopify discount.
- 56 checkout tests passed, including existing V10 and legacy pricing regression coverage. See `checkout/validation.json`.
- Remote checksums confirm the three live cart files remain unchanged; the four draft files match this package. See `remote-validation.json`.

## Before live activation

Follow `checkout/README.md`. Verify exact supplier/inventory and AutoDS mappings for the draft clone; its copied `CONTINUE` inventory policy does not prove stock. Reconcile the newest live theme and full checkout app before installing a focused patch. Preserve all other extensions and existing V10 pricing.

Replace the draft catalog snapshot with current published-variant availability in production. Deploy and verify the server pricing rule before enabling `checkoutReady`. Real cart/checkout must charge $39.95 + $0.00 + $0.00; expected combined totals are $104.90 / $154.90 / $199.90 for the 2/4/6-legging offers. A local test is not proof of a released Function.

Live activation requires the user's approval under the workspace AGENTS.md rule. Do not publish this draft theme. Upload only the reviewed cart files to the current live theme after approval, and only after the product/pricing/fulfillment checks pass.

## Rollback

Disable `upsell.trio.enabled` first, restore the three `before/` theme files, and remove only the newly added `snippets/sb-tank-trio-config.liquid` if no remaining file renders it. Follow the checkout README to restore the saved app release if a Function was activated. Do not delete products that have orders. This package has not activated the Function or published the clone.
