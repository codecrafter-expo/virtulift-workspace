# V10 fixed supplier-pack UI and cart patch

Staging only. Nothing in this directory writes to Shopify, AutoDS, a live theme,
or canonical `v10-shopify/src` / `after` files. Root supplies the catalog with real
pack-product IDs after reviewing the supplier map.

The customer keeps the same three offer toggles, four compact preset pills, pair
photographs, arrow controls, and swiping. Individual colour swatches are removed
from the pack picker because those actions would create an unfulfillable custom
pack. The selected pack's literal colour names appear below each pair. The main
hero image and thumbnail gallery remain untouched by this patch.

The old individual-legging size and length blocks are hidden. A new size block
lists only literal supplier options found in the selected pack catalog. All pairs
share that size. No S/M split, US numbered-size conversion, 7/8, or Full Length
assumption is introduced. A single supplier length is implicit, and a selector
appears only when metadata explicitly permits multiple supplier length options.

## Configuration

Pass a JSON document with:

```json
{
  "catalog": {"schemaVersion": 1, "enabled": false, "rows": []},
  "ui": {
    "defaultPresetByTier": {"1": "two-2", "2": "four-1", "3": "six-1"},
    "presets": [{
      "id": "four-1",
      "tier": 2,
      "label": "All Black",
      "supplierColours": ["Black", "Black", "Black", "Black"],
      "storeColours": ["Black", "Black", "Black", "Black"],
      "imageColours": ["Black", "Black", "Black", "Black"],
      "hexes": ["#080808", "#080808", "#080808", "#080808"],
      "sizeOrder": ["Small", "Medium", "Large", "X-Large", "XX-Large"],
      "lengthSelectable": false
    }]
  }
}
```

This example is intentionally incomplete: each preset needs actual catalog rows.
The catalog schema is defined by `../staged/resolve-supplier-pack.mjs`.
Each row also needs `shopify.handle` for the authoritative Ajax product preflight.
`storeColours` must match its catalog rows exactly; these are order contents.
`imageColours` only indexes the existing V10 gallery media. Do not treat a visual
alias as proof of exact supplier shade. `supplierColours` is customer-visible.
Optional `notice` can disclose a material pack-specific detail such as delayed
dispatch. The data asset includes no credentials.
Every row requires validated `presentation` metadata for the existing cart photos,
literal supplier colours and size. `make_disabled_config.py` reads the captured
`live-cart-reference/cart-images.json`; it does not generate substitute images.

```powershell
python celeste-bundle-sourcing/v10-shopify/pack-routing-20261110/staged-ui/build_staged_ui.py --config PATH_TO_REVIEWED_CONFIG.json
```

The output is eight scoped theme files and a hash manifest in `staged-ui/build`.
The builder asserts each exact source hook exists once and refuses output outside
its staging directory. It reads the captured current MAIN files in
`live-cart-reference/theme-source` and does not
run or change the existing canonical builder. Integrate these files only after
the actual ordinary pack products, server prices, and AutoDS mapping are ready.

`config.disabled.json` contains all 56 real draft variant IDs from `mapping.json`
and all 12 preset options. `make_disabled_config.py` reproduces it without network
calls. It remains disabled: the products are draft, inventory is zero, AutoDS
connection is pending, and discount isolation has not been live-verified.
Disabled staging allows size selection to review the layout; the resolver blocks
cart requests. Enabling the catalog must not invent stock.

## Cart contract and remaining verification

The browser wrapper calls the existing pure resolver. A successful resolution
submits `items: [resolved.item]`, where quantity is exactly **1**. It never falls
back to component products. The request has only `_clx_pack_*` tracking properties,
not the existing V10 component-discount properties or `_sb_*` split properties.

The caller first reads `/products/{handle}.js` and checks product ID, variant ID,
SKU, availability, and actual price before attempting any mutation. It then
reads the authoritative cart and checks one new line, its variant,
product, SKU, quantity, original price, final price, and currency. A wrong price or
ambiguous network response triggers removal by the unique attempt's line key only.
It retains unrelated cart contents and suppresses duplicate clicks. Failed
cleanup requires the customer to inspect the bag before retrying.

Focused offline tests do not prove Shopify checkout or AutoDS fulfillment. Before
deployment, verify the real pack SKU is excluded from old quantity discounts,
refresh supplier availability per literal size, verify AutoDS Buy ID and buy
quantity 1 with automation settings unchanged, run bot-tagged responsive browser
QA, and inspect checkout without placing an order. Test 2/4/6 packs, all preset
changes, size resets, sold-out options, mobile arrows/swipes, and unrelated cart
items. Keep the catalog disabled while those required mappings are incomplete.

## Activation sequence for Claude Code

1. V10 is already live. Back up the eight V10 target files and shared
   `assets/sb-cart.js` from current MAIN. Compare fresh reads against the packaged
   baselines and merge any intervening changes. Do not publish the draft theme.
   Preserve V7/V8 and all other shared files, including `sb-cart.css`.
2. Connect the 56 ordinary pack variants to their exact Amazon child Buy IDs in
   AutoDS. Buy quantity is 1 for every row. Preserve all existing automation and
   monitoring preferences. Check every size and colour composition.
3. Check current source stock and delivery, then update Shopify inventory and
   availability from verified data. Check the 4-pack Rich Mix delivery delay.
   Keep `DENY`; do not use continue-selling to bypass zero inventory.
4. Verify those dedicated pack product IDs do not receive the old component
   discount. The ordinary variant price is the whole pack: 6495/11495/15995 cents.
   Set each reviewed row's `mappedToAutoDS`, `shopify.available`, and
   `discountIsolationVerified` accurately; only then enable the catalog.
5. Build with the enabled reviewed config, and run
   `../staged-cart/build_cart_adapter.py`. Deploy the eight files from
   `build/manifest.json` together with `../staged-cart/build/assets/sb-cart.js`:
   nine files total. Existing assets not listed remain dependencies. The shared
   cart change is restricted to the three new pack product IDs.
6. Run bot-tagged V10 responsive/cart/checkout QA. Confirm one cart/order line
   with quantity 1 and a supplier pack SKU, full pack price, colour contents,
   supplier size, and matching AutoDS pack. Do not place a customer order.
   The storefront bag must still display 2/4/6 individual-looking rows with the
   live paid/FREE styling, correct garment count and bundle removal. These are
   view-only rows; native checkout still has one real pack line. Compare against
   `live-cart-reference/live-cart-393-tier-*.png` and the desktop captures.
7. Report the exact files, product/variant IDs, remaining mapping gaps, and
   rollback location. This staging package itself is not a deployment approval.

Validation completed locally: 11 cart contract tests, JavaScript syntax checks,
and the Edge UI fixture at 393px/1440px. The fixture confirmed four preset pills
in one row, literal sizes/colours, incompatible-size reset, hidden legacy fit
controls, disabled individual colour changes, and retained gallery elements.
This is not full Shopify visual QA or proof of AutoDS ingestion.
