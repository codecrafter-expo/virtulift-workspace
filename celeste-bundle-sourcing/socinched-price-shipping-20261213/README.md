# SoCinched legging - $15.70 + its own shipping rates (2026-12-13)

Product `7844806524979`
`/products/celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings`
100 variants (12 colourways x sizes). **All changes are LIVE.**

## 1. Price: $49.95 -> $15.70
100 of 100 variants, 0 errors. Rollback: `price-rollback-socinched-*.json`
(`productVariantsBulkUpdate` back to `price`, 25 at a time).

**compare-at was left at $54.99** - untouched, so the PDP now shows $54.99 struck through
against $15.70. That was not asked for either way; say the word and it moves.

Two things worth knowing, neither of which blocked the change:
- The store's price-endings convention is `.95` on sale items. `$15.70` is the figure that
  was asked for, so that is the figure that was set.
- This product is in the **`buy-2-get-1-free`** collection, so the per-product B2G1F
  Function applies: 3 pairs now bill at **$31.40**, against a ~$6.99/unit supplier cost
  (~$20.97) before ads.

## 2. Shipping: its own profile, nothing else in it
It used to sit in **AutoDS Free Shipping** (Rest of World, **$0.00**) alongside ~500 other
variants, so it shipped free.

New profile `98493464627` - **"UltraSculpt Scrunch - Standard $7.99 / Expedited $14.99"**,
location `2605 S Indiana Ave unit 201`, one Rest of World zone:

| method                       | price  |
|------------------------------|--------|
| Standard (3-5 Business Days) | $7.99  |
| Expedited (2 Business Days)  | $14.99 |

This mirrors the pattern the store already uses - `UltraSculpt B2G1`, `Twist Tank`,
`V2.0` are each a one-product profile.

**A variant belongs to exactly one delivery profile**, so associating these 100 moved them
out of AutoDS Free Shipping; nothing else came with them. Verified by walking the new
profile's `profileItems`: **1 product, 100 variants, 0 foreign**.

### !! `deliveryProfileCreate` silently dropped the zone
`profileLocationGroups` was passed on create and accepted **without a userError**, but the
profile came back with `profileLocationGroups: []` - no location group, no zone, **no
rates at all**, which is a checkout-blocking state for the product. The zone had to be
added in a second call, `deliveryProfileUpdate` with **`locationGroupsToCreate`**.
`tools/mr_add_zone.py` is that call. **Always read the zones back after creating a
profile** - the create reports success either way.

### Proof at checkout (`draftOrderCalculate`, NY address)
| cart                        | rates returned                                  |
|-----------------------------|-------------------------------------------------|
| this product alone          | Standard **7.99**, Expedited **14.99**           |
| Everyday High-Waisted Pocket Legging alone | Standard **0.00**, Expedited 9.99, Priority 35.00 |
| both together               | Standard **7.99**, Expedited **24.98**           |

The second row is the "no other product" proof. The third is **Shopify summing rates
across profiles** in a mixed cart (7.99+0.00, and 14.99+9.99) - inherent to per-product
profiles, not a defect.

Rollback: `shipping-rollback-*.json` holds each variant's previous profile; re-associate
them to `94263836723` and delete `98493464627`.

## 3. Sales channels - already done, nothing changed
All **11** publications already had it, Facebook & Instagram included: Online Store, POS,
Shop, Collective: Supplier, TikTok, Google & YouTube, **Facebook & Instagram**, FERMAT,
Celeste L'Amour: CELESTELAMOUR, AfterShip for TikTok, Amazon Channel - CED.
`publishedAt 2026-09-27`, status ACTIVE. No write was needed or made.

## Flag: this product now contradicts the site's free-shipping copy
The announcement bar reads "Winter Sale - Buy 1, Get 1 Free **+ Free Shipping**", and the
bag renders a free-shipping progress bar ("You've unlocked FREE SHIPPING!"). Both are
generic. A cart holding only this legging is now charged $7.99, so that copy is wrong for
it. Reads like a deliberate $15.70 + $7.99 free-plus-shipping offer - but the bar and the
bag have not been told.
