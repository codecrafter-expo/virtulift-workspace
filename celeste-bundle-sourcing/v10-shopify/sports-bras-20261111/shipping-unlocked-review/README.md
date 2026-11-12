# Shipping unlocked bar and savings footer — draft review

The current approved presentation uses a compact **You've unlocked FREE SHIPPING!** bar immediately above cart items, **only when shipping qualifies**. It scrolls with the items. Remove the old pinned green savings strip; retain the pinned **Your bag / Keep shopping** header and pinned footer.

Footer order:

1. **Total**, with the existing aggregate compare value struck through immediately to the left of payable. Both amounts are **20px**; comparison is muted and normal weight, payable is bold.
2. **Savings**, displayed as a minus amount using the existing savings calculation.
3. **Shipping**, showing **FREE** only where eligible under existing rules.
4. A decorative white **16 × 18px lock**, then **Checkout Securely** with an **8px gap**, centered as one group. Do not repeat payable in the button. The accessible name stays exactly Checkout Securely.

The payable total still appears once. Reuse existing authoritative compare/savings/shipping logic; do not invent comparison values or declare every cart shipping-eligible. A native sports-bra pack contributes **$69.99 compare**, **$39.95 payable** and **$30.04 savings** once despite its three visible rows. Pricing, checkout destination, quantity and fulfillment are unchanged.

## Scope and status

This revision changes the three cart presentation files: `assets/sb-cart.js`, `assets/sb-cart.css` and `sections/sb-cart.liquid`. The complete reviewed handoff remains five keys, including the unchanged bra configuration and marked global last-product tracker. No product, Function, AutoDS, inventory, theme-role or live publishing change is authorized.

| Check | Status |
| --- | --- |
| Compact qualifying shipping bar scrolls above items | Passed at 320px, 393px, 430px and 1440px |
| Old sticky savings strip removed | Passed at 320px, 393px, 430px and 1440px |
| Header/footer remain pinned; items reachable | Passed at 320px, 393px, 430px and 1440px |
| Total → Savings → Shipping → Checkout Securely | Passed at 320px, 393px, 430px and 1440px |
| Compare and payable both 20px; comparison muted/normal | Passed at 320px, 393px, 430px and 1440px |
| Savings minus amount; authoritative totals unchanged | 31 behavior checks passed; compare/payable/savings preserved |
| Draft deployment/readback and live unchanged | Five scoped hashes match UNPUBLISHED draft 147176914995; three checked live cart files unchanged |
| Actual Shopify bra add/remove/checkout | Unverified |

Prior `total-compare-review/`, `single-total-review/` and pinned-layout checks remain historical evidence. Current verification must use this revision's reports and screenshots.

The actual Shopify limitation is unchanged: the last completed attempt cleared its isolated cart (HTTP 200), then hit 429 adding leggings before the bra action; cleanup was unconfirmed (`../compact-update/qa-draft/qa-393.json`). A later bounded attempt produced no viewport checkpoint or QA result and was stopped (`../sticky-footer/qa-draft/attempt-status.json`). No successful bra transaction or order was observed. Local simulations and theme readback do not prove checkout acceptance.

Current evidence: `qa/results.json`, `theme-before.json`, `theme-after.json`, `deploy-result.json` and `deployment-verification.json`. Four simulated cases / 12 states cover initial, scrolled and reduced viewport height, with zero storefront requests, no order, overflow or runtime errors. The compact shipping bar retains 14px side insets. Payable remains 20px / 600; comparison is 20px / normal weight. Source and pre-revision backups are included.

Verified draft MD5s: JS `9d2eb9444b3d5f29d3f1e065fb1c95d9`, CSS `45df938d6beb6ab4cec79ec3c7015f2e`, Liquid `ff8774e2ffd4d1bd3634ee6a748020f8`. Navigation and bra configuration are unchanged by this revision.

Latest follow-up: the decorative lock is a CSS-only addition. Its refreshed CSS readback is verified (all five scoped hashes match and checked live files remain unchanged); responsive verification passed in all four cases / 12 states, including the 16 × 18px icon, 8px gap and centered group. Updated screenshots and `qa/results.json` include the lock. See `lock-deploy-result.json`.
