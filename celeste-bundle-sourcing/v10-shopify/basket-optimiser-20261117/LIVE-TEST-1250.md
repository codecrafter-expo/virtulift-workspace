# Live test: order #1250, 2026-11-18

A real order placed through the live storefront, rewritten in place, and followed into AutoDS.
Purpose: settle whether **AutoDS re-reads a Shopify order after an order edit**, which gated the
whole in-place-rewrite design.

**Answer: it does not. The rewrite does not reach AutoDS.**

## Setup

| | |
|---|---|
| Auto Order | **switched OFF first**, verified after reload |
| Traffic | tagged `CelesteQAbot`, so the run is filed as a bot session |
| Paid | $0.00 - codes `QAZERO-RW1118` (100% off) + `QASHIP-RW1118` (free shipping) |
| Card details | none entered; a $0 order skips payment |

`celestelamour.com` answered the tagged UA normally. The note saying Cloudflare blocks CelesteQAbot
on the apex domain is **out of date** - both origins returned 200.

## What was bought

B2G2F at 3XL: Black + Volcanic Ash + Carbon + Carbon - deliberately the owner's own book row.
The cart also auto-added **Package Protection $2.99**, which was left in on purpose to prove the
rewrite touches only V10 lines.

Order **#1250** (`6243532537907`), confirmation `HVIQV9Z3M`: 4 V10 lines + Package Protection,
subtotal $262.79, discount -$262.79, total **$0.00**.

## The rewrite

Planned from `BASKET-BOOK.csv`, committed with `orderEditCommit(notifyCustomer: false)`:

```
REMOVE  4x V10 lines  ->  currentQuantity 0 (kept as the record of what was sold)
ADD     CLX-V10-S1-BK-3XL     B0FVSMZC4W   1x Black single
        CLX-V10-S1-VA-2XL     B0CBS4LKXJ   1x Volcanic Ash single
        CLX-V10-P2-TWO7-2XL   B0GYX635G9   1x Carbon 2-pack
```

Exactly the three lines asked for. Afterwards: total $0.00, **outstanding $0.00**, Package
Protection untouched, originals listed under "Removed" with their bundle properties intact.

### A bug the live run found

The planner **refused** this order at first: `could not determine what the customer paid`. A fully
discounted order legitimately nets $0, and the guard was `target <= 0`. Relaxed to `target < 0`;
$0 is a real total, not a failure. No synthetic test would have caught this, because every fixture
had a non-zero total.

## The finding

AutoDS ingested the order **before** the edit and never re-read it. Its order list holds the
**original four single lines**:

| AutoDS line | BUY | SELL |
|---|---|---|
| Volcanic Ash 7/8 3XL | `B0CBS4LKXJ` | `8057659490355` |
| Carbon 7/8 3XL | `B0CBT9R4FM` | `8057659490355` |
| Carbon 7/8 3XL | `B0CBT9R4FM` | `8057659490355` |
| Black 7/8 3XL | `B0FVSMZC4W` | `8057659490355` |

Zero `CLX-V10-*` SKUs. No mirror line, no 2-pack line. AutoDS would have bought **4 singles at
$39.96** rather than the **$34.97** basket - the un-optimised cost, and the wrong items.

All four sit at **Pending** and nothing was purchased, because Auto Order was off. That safety step
is the only reason this cost nothing.

## What it means

**The in-place rewrite cannot work on its own.** Editing the order after AutoDS has seen it changes
nothing on AutoDS's side. Three ways forward, in order of how well they are evidenced:

1. **Internal order.** A new order is a new object; AutoDS ingests it fresh, with no re-read
   problem. This is now the better-evidenced route, which inverts the earlier comparison.
2. **Rewrite before AutoDS ingests.** Needs the edit to land inside AutoDS's polling window.
   Untested, and a race by construction.
3. **Unmap `8057659490355` first.** AutoDS then cannot act on the original lines at all. Whether
   it would later pick up the rewritten lines is still unknown and would need its own test.

## Clean-up still owed

- **4 Pending AutoDS lines on #1250.** If Auto Order is switched back on they may be bought -
  roughly $40 of real leggings shipped to a fake address. Cancel or delete them first.
- **Auto Order is still OFF.** Real orders will not be bought until it is switched back on.
- Test discount codes `QAZERO-RW1118` and `QASHIP-RW1118` expire 2026-11-20; both are single-use
  and already consumed.
- Order #1250 is a $0 test order and should be excluded from reporting.

## Correction: the test order's line pricing was not representative

The checkout showed all four lines at $64.95 with subtotal $262.79 and only `QAZERO-RW1118`
applied. A correct B2G2F cart shows two lines at $57.48/$57.47, two at $0.00 with
`BUY 2, GET 2 FREE (-$64.95)` badges, and a $114.95 subtotal.

The 100%-off code **suppressed the B2G2F automatic**. Both are product-class discounts and this
store's combination settings do not let them coexist, so Shopify kept the code and dropped the
automatic.

The order total was right at $0.00, so the AutoDS finding stands unaffected - that depended on
which line items existed, not what they cost. But the **rewrite's money arithmetic was not
exercised live**, only on the synthetic fixture. Calling it verified was wrong.

Any future test needs a code that **combines with product discounts**, or no code and a real
payment, or the pricing path is not being tested at all.

## Clean-up done 2026-11-18

- All four pending AutoDS lines on #1250 set to **Canceled**, verified after reload. Nothing is
  queued to buy.
- **Auto Order deliberately left OFF** at the owner's instruction, pending another test order.
  Real orders are not being bought while it stays off.
