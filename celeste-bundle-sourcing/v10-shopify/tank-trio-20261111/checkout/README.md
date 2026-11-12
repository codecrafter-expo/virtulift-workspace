# Tank trio checkout staging

This folder is a local implementation, not a deployed Shopify Function. The tank clone is DRAFT. No Function deployment, app release, product publication, AutoDS mapping, live theme write, or order is performed by these files.

## Offer and product isolation

The requested offer is three tanks for **$39.95 total**: slot 1 costs $39.95 and slots 2–3 cost $0.00. The existing tank product `7847446249523` stays at $19.95 per unit. A discount cannot increase its price to $39.95, so the offer uses the separate, dedicated clone `8065696399411` (`ultrasculpt-twist-tank-cart-trio-draft`). Its 99 variants each have a $39.95 base price and no per-unit compare-at price.

The frontend may show the requested **$69.99 trio comparison once**, at the offer/bundle level. Do not assign $69.99 to all three cart rows or turn it into $209.97. This comparison is not used by the pricing Function and is not established here as a historical selling price.

`src/tank-trio-config.mjs` contains the exact clone product ID and all 99 clone variant IDs with trusted color/size dimensions. It is generated from the captured catalog, not from shopper-entered properties. Updating a clone ID or adding a new variant requires updating the trusted catalog and retesting before release.

## Add-to-cart contract

Use one `/cart/add.js` request containing three items, each with `quantity: 1`. Even when all colors match, retain the three different slot properties so Shopify does not merge them.

| Property | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|
| `_clx_tank_trio` | same unique group ID | same ID | same ID |
| `_clx_tank_slot` | `1` | `2` | `3` |
| `_sb_set` | same group ID | same ID | same ID |
| `_sb_pair` | `1` | `2` | `3` |
| `_sb_addon` | `1` | `1` | `1` |
| Actual result after valid server discount | $39.95 | $0.00 | $0.00 |

Group IDs accept 1–128 ASCII letters, digits, underscores, or hyphens. Use fresh IDs for each trio. Do not reuse a legging group ID or submit a money value as an authoritative property. All three clone variants must have the same trusted size. Colors may repeat.

The frontend picks and displays the matching colors. Backend eligibility is the verified tank clone, valid dimensions, complete group, exact actual base prices, and currency conversion—not a client `free` flag. A complete tank trio remains eligible if the customer later removes their leggings.

**Remove and quantity controls must operate on the entire trio.** Removing one tank or changing a tank quantity invalidates the group and leaves the remaining clone units at their undiscounted $39.95 base. On a partial/error add, reload the actual cart and remove all lines belonging to that attempted group. Do not display a successful $39.95 bundle when Shopify returned only a partial group or no discount. Render actual `final_price`/discount allocations; never force two $0.00 prices client-side in a real checkout cart.

## Integration scope

Target app directory: `C:/Users/keita/OneDrive/Desktop/celeste-checkout-functions`.

Target extension: `extensions/celeste-b2g1f-per-product`.

Only four runtime files are new or modified:

1. `src/tank-trio.mjs` — validates and prices dedicated tank groups.
2. `src/tank-trio-config.mjs` — exact trusted clone and variant catalog.
3. `src/run.mjs` — composes tank → V10 → mix-match → legacy rules.
4. `src/cart_lines_discounts_generate_run.graphql` — adds the two tank attribute aliases and merchandise variant `id`.

The other files in staged `src/` are unchanged copies used for regression testing. Preserve the original `index.js`, V10 module, mix-match module, and legacy module. Reconcile any newer checkout changes before copying the four files. Never overwrite an entire checkout app with this staging directory.

All clone lines are removed from the remaining-lines collection before existing rules run, even malformed, unmarked, or quantity-edited clone lines. They cannot accidentally receive the legacy buy-2/get-1 discount.

## Verification already available locally

From this folder: `npm test` (or `node --test tests/*.test.mjs`). The regression suite intentionally reads the unchanged original app's baseline `run.mjs`; preserve the Desktop folder structure or update that one test import to a verified baseline when transferring the package. The actual-catalog tests read the adjacent `draft-clone.json` and `tank-catalog.json` snapshots.

Coverage includes the 26 existing V10 cases, genuine $0.00 free allocations, all-black slots, multiple groups, invalid/duplicate slots, quantity tampering, incomplete groups, wrong variants, same-size validation, currency precision, original tank isolation, 162 legacy/mix-match replay scenarios, and mixed V10+tank totals of $104.90 / $154.90 / $199.90. This does not prove that a remote Shopify Function is deployed or that payment/fulfillment works.

## Future deployment sequence

1. Refresh the live app version, original tank prices, draft clone state, inventory, exact variants, and the active automatic discount. The recorded prior active app version was `v10-cart-20261110`, but re-read it; do not assume a historical snapshot is current.
2. Resolve the fulfillment mapping described below. Verify inventory/availability before offering a clone for purchase. The clone snapshot inherited `CONTINUE` inventory policies, including zero/negative quantities; do not interpret this as verified supplier stock.
3. Back up the current original checkout source and active release identifier. Apply only the four runtime files to the **complete** app, rerun this suite plus original extension checks, regenerate Function types, and build the Function. Validate the updated GraphQL query against the extension schema. Review the exact diff.
4. Do not publish/release based solely on this staging README. This task authorizes a draft preview, not live checkout pricing activation. Once activation is explicitly authorized, use the full app with **`--config delivery-dates`**. Stage with `--no-release`; do not use an extension-only project, `--allow-deletes`, or a partial extension set. The similarly named `celeste-checkout-functions` app config is not interchangeable.
5. Compare candidate versus current remote version using the existing `v10-validation/compare-app-versions.mjs` tooling. Require identical app configuration and all other extension behavior. If UI assets differ only by version paths, use the existing byte-level relocation audit instead of ignoring changed paths globally.
6. After the approved release and controlled clone publication, use CelesteQAbot for a real cart/checkout QA session. Verify 3 actual tank cart lines, one paid $39.95/two $0.00 allocations, variant/color/size identity, each V10 tier, original single tank unchanged, all-black grouping, whole-trio removal, reload, discounts at checkout, shipping, and tax. Test supported market currencies explicitly; a nonstandard Markets override can fail the exact-price guard. Do not place an order without authorization.
7. If the real discount is absent or price allocation differs, disable the trio frontend and revert to the saved app release. Never mask an incorrect server total with frontend pricing.

## Fulfillment handoff (not completed in AutoDS)

`fulfillment-map.csv` maps all 99 source variants to clone variants by exact literal color and size and includes every captured source SKU. `clone_sku` is blank because the clone snapshot did not query it; a blank is not a claim that Shopify has no SKU. Every row is deliberately marked `UNVERIFIED_IN_AUTODS`.

Creating a Shopify clone or copying a SKU does **not** establish its AutoDS supplier mapping. Before selling this product, verify the clone SKU and inventory item for each offered variant, connect the exact supplier child/color/size in AutoDS, save/reload, and independently inspect the mapping. Preserve standing monitoring/auto-order settings. This implementation creates three tank order lines so the paid/free allocations are real; it does not consolidate the tanks into one supplier-pack order line. Existing V10 legging fulfillment is unchanged.
