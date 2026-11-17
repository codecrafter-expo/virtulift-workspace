# V10 pre-AutoDS preflight — PDP to cart to checkout to products

Audit run November 17, 2026 against live data: the MAIN theme `146022301747`, the live product
`8057659490355`, and the Shopify Admin API. **Read-only — nothing was changed.**

**Verdict: the chain is structurally correct for AutoDS.** The PDP emits one cart line per pair, each
carrying a real variant ID, so every order line resolves to a mapped variant. Four things need
fixing first, one of them a hard blocker on 7 of 96 variants.

## Verified correct

**1. The PDP emits one line per pair, with real variant IDs.** From the live theme file
`assets/clx-v10-cart.js` (updated 2026-11-11, md5 `801b788363e8db15e5bf01d7261b7de4`):

```js
const items = pairs.map((pair, slot) => ({
  id: Number(pair.variant.id), quantity: 1, properties: {
    _clx_v10_bundle: id, _clx_v10_tier: String(n), _clx_v10_slot: String(slot), ...
  }}));
await request(call, 'cart/add.js', { items });
```

A 6-pair bundle is **6 cart lines, each quantity 1, each a real variant**. This is exactly what
AutoDS needs — it maps variant to supplier item and fulfils per order line. Nothing is collapsed
into a single line, and no line is a placeholder.

**2. The theme hard-verifies the bundle before accepting it.** `verify()` requires the group total to
equal the tier price exactly (`6495` / `11495` / `15995`) **and** exactly `n` lines to be $0:

```js
if (slot % 2 === 1 && cents !== 0) return false;      // free slots must be zero
return sum === totals[n - 1] && free === n;           // and the total must be exact
```

If the discount fails to apply, `readVerified` returns null, the theme **removes its own bundle** and
shows an error. A mispriced bundle cannot reach checkout silently. At tier 3 the paid lines come to
$159.95 across three lines (~$53.32 each) with three lines at $0.

**3. Unavailable variants are blocked with a clear message**, not silently dropped:

```js
if (v.available !== true) throw new Error('Pair ' + (index + 1) + ' is unavailable in that colour and size...');
```

**4. Product and channel state is right.** `8057659490355` is ACTIVE, `publishedAt` 2026-11-10,
published to the Online Store channel, template `square-hero-v10`, `onlineStoreUrl` live, 96 variants
with Color / Length / Size options and a SKU on every one.

## Blockers

> **Update, 2026-11-17:** blockers 1 and 2 are fixed. All 96 variants were switched to
> `inventoryPolicy: CONTINUE` and every one now reads `availableForSale: true`. See
> `../inventory-policy-20261117/`, which holds the rollback payload. Blockers 3 and 4 stand.

### 1. ~~Seven of 96 variants are unbuyable~~ — RESOLVED 2026-11-17

All 96 variants are `inventoryPolicy: DENY` with tracked inventory, and these have hit zero or below:

| Variant | Qty | `availableForSale` |
|---|---:|---|
| Black / Full Length / L | **-4** | false |
| Hot Fudge / 7/8 Length / 3XL | 0 | false |
| Hot Fudge / 7/8 Length / 4XL | 0 | false |
| Hot Fudge / Full Length / 3XL | 0 | false |
| Hot Fudge / Full Length / 4XL | 0 | false |
| Carbon / 7/8 Length / 4XL | **-1** | false |
| Carbon / Full Length / 4XL | 0 | false |

A customer who picks any of these in a bundle is stopped at Add to Bag. Because a bundle is
all-or-nothing, **one dead variant kills the whole order**, not just that pair. Black / Full Length / L
is the worst of these — a mainstream size in the best-selling colour.

### 2. ~~DENY + tracked is the wrong policy for dropshipping~~ — RESOLVED 2026-11-17

Every variant carries 1–10 units against a supplier with effectively unlimited stock. Inventory only
ever decrements, so variants will keep falling off the picker and killing bundles. Three of the seven
above are already negative, which means they sold past zero and then locked.

For a dropship product the policy should be **CONTINUE** (keep selling when out of stock), or
inventory should be untracked. That is a product-level decision, not something to fix by topping up
counts by hand.

### 3. SKU collisions across 16 products

The V10 SKUs are not unique to V10. `hl-everyday-leggings-high-rise-full-length-side-pocket-black-7-8-length-xs`
is on **16 variants across 16 products** — including three other ACTIVE ones (*Sculpt High-Rise
Pocket Legging*, *UltraSculpt™ High-Rise Pocket Legging* ×2) plus V2, V4, V5, V5 BOGO, V6, V7, V8 and
several packs/copies.

The mapping connected on November 17 is **not affected**, because it was done through the Connect
screen's per-variant dropdowns, which bind to this product's variant IDs. But:

- **Never re-import the AutoDS CSV.** `AUTODS-CONNECT.csv` keys on `VariantSKU`, which is ambiguous
  across 16 products. Use the UI mapping that is already in place.
- If another of those ACTIVE products is also sellable, it needs its own mapping — orders from it
  will not be covered by V10's.

### 4. The three pack products are not sellable

| Product | ID | Status | Published | Inventory |
|---|---|---|---|---:|
| V10 - 2 Pair Fixed Pack | 8063828328499 | DRAFT | no | 0 |
| V10 - 4 Pair Fixed Pack | 8063827378227 | DRAFT | no | 0 |
| V10 - 6 Pair Fixed Pack | 8063827443763 | DRAFT | no | 0 |

They also carry `inventoryPolicy: DENY` with 0 stock, so publishing alone would not make them
buyable. Only relevant if you take the fixed-pack route; the custom-bundle path does not use them.

## Not verified

**The discount actually firing.** I could not complete a live cart test — the storefront served a bot
verification challenge ("Verifying your connection...") to the CelesteQAbot-tagged request, and I did
not work around it. The theme's `verify()` gate means a broken discount would surface as a failed
bundle rather than a mispriced order, and the page is live and selling, so the mechanism is very
likely working. **It has not been observed in this audit.**

To close it: add a 6-pair bundle on the live PDP by hand and confirm the bag shows three lines at
$53.32/$53.32/$53.31 and three at $0.00, totalling $159.95.

**One drift note:** the repo's `v10-shopify/src/clx-v10-cart.js` and the live theme file differ —
`_sb_name` is `'UltraSculpt Leggings - Buy n, Get n FREE'` in the repo but `'UltraSculpt Leggings'`
live. Cosmetic, but it confirms the repo source is not a reliable stand-in for the live theme. The
findings above were read from the live file.

## What to do before mapping anything else

1. **Switch the 96 variants to `CONTINUE`** (or untrack inventory). This fixes the 7 dead variants and
   stops new ones appearing. Highest value, lowest risk.
2. **Re-check the 7 variants** resolve after the change.
3. **Confirm the discount by hand** on the live PDP, per above.
4. **Do not re-import the AutoDS CSV** — SKU collisions make it ambiguous.
5. Leave the pack products alone unless you take the fixed-pack route.
