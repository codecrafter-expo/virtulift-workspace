# Preserve the live cart while fulfilling one supplier pack

This is a **staged presentation adapter**, not a remote deployment. It patches the
current readable MAIN-theme `assets/sb-cart.js` snapshot in
`../live-cart-reference/admin-assets/`. Keep the current live `sb-cart.css`
unchanged. Do not restore an older cart renderer from `after/`.

The real Shopify cart contains one ordinary pack variant at quantity 1. The cart
renderer presents its contents as the same two, four or six garment rows used by
the live V10 cart. These rows exist only in memory during rendering. They must
never become cart lines, Shopify bundle components, order lines, fulfillment
lines or analytics items.

## Preserved appearance

- Existing row image, clean “UltraSculpt Leggings” name, colour/size text, spacing,
  price column, paid offer text and red FREE badges.
- Same alternating paid/free row order, Remove bundle buttons and cart header
  physical-garment count.
- Same footer, shipping/savings display, checkout control and cross-sell markup.
- No component prices or discounts are sent to Shopify. The actual parent
  `final_line_price` is allocated across paid visual rows with exact cent
  rounding; included rows display FREE. The live $64.95-per-pair comparison
  reference is preserved, not increased. The authoritative cart total remains
  Shopify `cart.total_price`.
- Every visible Remove bundle button points to the **real parent line key** and
  removes exactly that one pack. No separate free-item removal or quantity edit
  is introduced. Unrelated cart items remain untouched.

## Private display metadata contract

The resolver/add-to-cart code must attach this JSON string as `_clx_pack_view` to
the single actual pack item:

```json
{
  "v": 1,
  "size": "Medium",
  "length": "",
  "pairs": [
    {"colour": "Black", "image": "https://cdn.shopify.com/s/files/.../black.png", "imageColour": "Black"},
    {"colour": "Navy", "image": "https://cdn.shopify.com/s/files/.../carbon.png", "imageColour": "Carbon"}
  ]
}
```

`pairs` must contain exactly the pack's 2/4/6 entries, in the preview order. Use
literal supplier colours for `colour` and the exact actual variant Size for
`size`. `imageColour` is optional; it preserves the existing colour-family alias
used by the tank cross-sell. It is not evidence that shades or construction are
identical. Use current Celeste product-media URLs, not new generated artwork.
The main hero gallery is not changed. `length` may be omitted/empty when the
supplier exposes no selectable length; never repeat the old 7/8 / Full Length
choice for a pack that has no such variant.

Only the three actual ordinary pack product IDs (8063828328499, 8063827378227,
8063827443763) can expand into presentation rows. Their pack count is derived from
the ID, not customer-editable JSON. Invalid/missing metadata safely falls back to
the ordinary parent row; the add flow should prevent this case by requiring
complete view metadata before submission. Private `_clx_pack_*` properties are
display/trace metadata only. Do not attach `_sb_*` or `_clx_v10_*` component tags.

## Build and verify

```powershell
python staged-cart/build_cart_adapter.py
node --check staged-cart/build/assets/sb-cart.js
node --test staged-cart/pack-view.test.mjs
```

The output is **one additional scoped theme file** `assets/sb-cart.js` with a
source SHA-256 and output hash in `build/manifest.json`. Exact-source assertions
refuse a changed baseline. Re-fetch current live source before final deployment
and incorporate intervening changes; do not overwrite newer cart work blindly.

Fifteen focused tests passed: 2/4/6-row display, cent rounding, repeated packs,
legacy isolation, malformed metadata and unsafe-image handling, identical live
row markup (except the required parent removal target), physical count/footer
parity and one-key removal. The paid/free cent allocation also matches the actual
bot-labelled live-cart capture for all three offers. These are local runtime tests, not proof of a live
checkout or AutoDS ingestion. Verify the real live cart with bot-labelled
2/4/6-pack adds after the pack mappings and routing are ready.

The cross-file test also exercises all 56 actual draft routes through the resolver
and a JSON persistence round-trip, using recorded Shopify prices and exact
Color/Size options. It verifies literal colours/sizes, the current live cart photo
URLs, length text, one parent key, and doubled pack quantities. Availability and
mapping flags are changed only on an in-memory test copy; the on-disk catalog
remains disabled.

The standard Shopify checkout should show **one named pack line with its colour
contents and supplier size**, not six independently priced order lines. Matching
the storefront cart's six visual rows inside Shopify checkout would require a
separate checkout presentation capability; do not use component expansion to
achieve it because that would defeat the single AutoDS item requirement.
