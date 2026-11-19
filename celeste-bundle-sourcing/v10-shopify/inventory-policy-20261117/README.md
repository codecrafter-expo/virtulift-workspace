# V10 inventory policy: DENY → CONTINUE

Applied November 17, 2026 at the owner's instruction, to product `8057659490355`
(UltraSculpt High-Waisted Tummy Control Leggings V10.0) on the live store.

## What changed

All **96 variants** moved from `inventoryPolicy: DENY` to `inventoryPolicy: CONTINUE`.
Inventory stays **tracked**, and no quantity was altered — `totalInventory` is 820 before and after.
Only the oversell policy changed.

```
mutation productVariantsBulkUpdate(productId, variants: [{ id, inventoryPolicy: CONTINUE }])
  -> 96 variants returned CONTINUE, userErrors: []
```

## Why

Every variant was `DENY` with tracked stock against a supplier with effectively unlimited supply, so
inventory only ever decremented. Seven variants had already reached zero or below and were
unbuyable. Because a V10 bundle is all-or-nothing — the theme's `validate()` rejects the whole
bundle if any pair is unavailable — **one dead variant killed the entire order**, not just that pair.

## Result — verified by a fresh read after the change

**All 96 variants now report `availableForSale: true`. Zero unavailable.**

The seven that were blocked:

| Variant | Qty | Before | After |
|---|---:|---|---|
| Black / Full Length / L | -4 | unavailable | **available** |
| Hot Fudge / 7/8 Length / 3XL | 0 | unavailable | **available** |
| Hot Fudge / 7/8 Length / 4XL | 0 | unavailable | **available** |
| Hot Fudge / Full Length / 3XL | 0 | unavailable | **available** |
| Hot Fudge / Full Length / 4XL | 0 | unavailable | **available** |
| Carbon / 7/8 Length / 4XL | -1 | unavailable | **available** |
| Carbon / Full Length / 4XL | 0 | unavailable | **available** |

Negative counts are untouched and will stay negative until inventory is corrected; under `CONTINUE`
they no longer block a sale.

Every colour-and-size combination the picker offers is now purchasable, so no customer selection can
fail at Add to Bag for stock reasons.

## Rollback

`ROLLBACK-to-DENY.json` holds the exact prior state — all 96 variants at `DENY`. Apply it with the
same `productVariantsBulkUpdate` mutation to revert. `apply-CONTINUE.json` is the payload that was
used, kept so the change can be re-applied or diffed.

## Scope and cautions

- **This product only.** No other product, theme file, discount or channel was touched.
- **Overselling is now possible.** Shopify will accept orders past zero. For a dropship product
  that is the intent, but stock counts no longer act as a brake — supplier availability is the real
  constraint, and AutoDS holds three ASINs (`B0FVSL6RXW`, `B0FVSNPY34`, `B0FVSL7S5H`) that will not
  fulfil until cleared.
- **Inventory counts are still stale** (1–10 per variant, some negative). The policy change makes
  them non-blocking; it does not make them accurate. Real stock sync belongs in AutoDS once
  monitoring is enabled.
- The other blockers from `../preflight-audit-20261117/` are unchanged: SKU collisions across 16
  products (do not re-import the AutoDS CSV), the three DRAFT pack products, and the still-unobserved
  live discount application.
