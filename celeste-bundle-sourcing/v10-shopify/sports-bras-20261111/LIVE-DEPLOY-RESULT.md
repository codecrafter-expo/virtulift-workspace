# Live deployment result — 2026-11-12

**MAIN 146022301747.** Six keys installed, every one byte-identical to the reviewed draft
`147176914995`, which stayed UNPUBLISHED. No products, Functions, inventory, AutoDS or
other templates touched. The obsolete `snippets/sb-tank-trio-config.liquid` was NOT copied.

| key | before | after |
|---|---|---|
| snippets/sb-bra-pack-config.liquid | (absent) | 35f9e791 |
| sections/sb-cart.liquid | 8d59d255 | 8794f413 |
| assets/sb-cart.css | 12dafbbd | 2aa68261 |
| assets/theme.js | 04145f7c | a1f09a52 |
| sections/clx-square-pdp-v10.liquid | a4760fe2 | 0e5fcbda |
| assets/sb-cart.js | b3abcc89 | b4d2ec44 |

Uploaded dependencies-first with the cart renderer last, so the old renderer kept working
until the final write rather than a new renderer briefly running without its catalog.

**theme.js was a MERGE, and that was proved, not assumed:** live was an exact PREFIX of the
draft, with exactly 2061 characters of the marked tracker appended. Every unrelated live
byte survives.

## Verified live  ✅

- PDP main benefits: the exact four, row-major, 2x2, no clipping, fonts 11.5 / 12 / 12.5px
  at 320 / 393-430 / 1440 — checked against the painted boxes at four widths.
- PDP under-ATC assurances: Secure Payments / Customer Support / 30-Day Guarantee /
  Free Shipping, four columns on one row, 24px icons, exactly two text lines each.
- Cart config as served to the browser: bra pack `enabled`, product 8065744306227,
  "UltraSculpt™ Sports Bras", 3995 with compare 6999, **13 packs / 52 variants**, sizes
  exactly S/M/L/XL. Protection `enabled`, product 8066080047155, variant 45331661324339,
  299, available.
- `window.CelesteLastProduct` is live, so the theme.js tracker is running.
- MAIN designation unchanged; draft still unpublished.

## Cart verified live — tier 1 complete  ✅  (update, throttle lifted)

The throttle cleared and the 2-legging tier was exercised end to end on the live theme:

| check | result |
|---|---|
| native pack line | **1 line, quantity 1, $39.95** |
| visual component rows | **3** — one paid, two at $0.00 |
| protection default ON | **$107.89** |
| explicit opt-out | **$104.90** |
| persisted after reload | **$104.90** |
| remove one visual row | whole native pack gone |
| protection line | 1, `requires_shipping: false` |

That settles the architecture the whole package rests on: one real Shopify line behind
three customer-facing rows, and a $2.99 fee that is genuinely optional and genuinely
persists its opt-out. Protection is now verified as **billed**, not merely configured.

A separate live capture of the 4-legging tier (`qa-live/live-cart-4-legging.png`) shows
Total **$117.94** against a struck **$262.79**, savings −$144.85, Shipping FREE, the
unlocked-shipping bar, `UltraSculpt™ Leggings` titles, $0.00 free rows with badges and
dashed borders, Remove bundle on every row, and Package Protected toggled on at $2.99.

## Still NOT verified live  ⛔


**The 4- and 6-legging tiers with a bra pack.** Those two runs stopped at HTTP 429; the
storefront allows roughly one full tier per throttle window. Outstanding:

- totals $154.90 / $199.90 off and $157.89 / $202.89 on
- the $69.99 comparison and $30.04 savings counted once at those tiers
- other supplier pack/size combinations
- checkout-stage pricing (no checkout is submitted by this QA)

`sb_qa_cart.py` runs all three tiers and is committed; re-running it when the throttle is
clear covers tiers 2 and 3. Tier 1 having passed makes these a repetition of a proven
path rather than an unknown.

Per the prompt these were stopped and recorded rather than retried. The deployed bytes are
identical to the draft on which this path passed real-Shopify QA
(`polish-review-20261111/qa-draft/results.json`), but that is inference, not live proof.

**This matters more than usual**: protection is a real **$2.99 default-ON charge**. It was
verified as configured, not as billed.

Still outstanding from the package itself, unchanged by this deployment:
2/6-legging combinations, other pack/size combinations, and checkout-stage pricing.

## Policy mismatches — still unresolved

The package flags two and includes no fix:
- the refund policy excludes sale items while these sale bundles promise 30-day money back;
- the shipping policy states free over $75 while these offers promise free shipping.

Both are customer-facing promises now live on the PDP and in the cart.

## Rollback

`rollback-live-20261112-001148/` holds the five pre-existing files with per-file md5.
`snippets/sb-bra-pack-config.liquid` was absent before, so rolling back means deleting it.
