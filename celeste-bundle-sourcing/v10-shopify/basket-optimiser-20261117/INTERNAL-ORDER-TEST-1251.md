# Internal order #1251: it works, and it exposed a double-buy within the hour

Live test 2026-11-18/19. One internal order, created against the basket of customer order
`#1250`, read back in AutoDS.

## Result: the route works

AutoDS imported `#1251` on its own, within minutes, and resolved **all three lines to the correct
supplier items**:

| internal order line | SKU | AutoDS buys | cost |
|---|---|---|---:|
| mirror single, Black 3X-Large | `CLX-V10-S1-BK-3XL` | **B0FVSMZC4W** | $9.99 |
| mirror single, Volcanic Ash XX-Large | `CLX-V10-S1-VA-2XL` | **B0CBS4LKXJ** | $9.99 |
| 2 Pair Fixed Pack, XX-Large | `CLX-V10-P2-TWO7-2XL` | **B0GYX635G9** | $14.99 |
| | | **total** | **$34.97** |

`BASKET-BOOK.csv` for `B2G2F / 3XL / 1x Black + 1x Volcanic Ash + 2x Carbon` says **$34.97,
saving $4.99**. The live read matches the book to the cent.

This is the thing the in-place rewrite could not demonstrate and the Cart Transform could not be
asked without shipping a function: **a pack reached AutoDS as a pack, and the customer's order was
never touched.**

Status on all three lines is `Pending`, not `Ordered`, because **Automatic orders is OFF** —
verified in Supplier Settings → Orders before anything was created. Nothing was bought.

## Correction: AutoDS DOES re-read an edited order

On 2026-11-18 I concluded from `#1250` that "AutoDS does not re-read an edited order", and that
conclusion is **wrong**. It is wrong in the commit `a0933041` and anywhere downstream of it.

Looking at the same order today, the three lines the in-place rewrite added to `#1250` are present
in AutoDS and were sitting at `Pending`:

```
#1250-45395150471219   2 Pair Fixed Pack      B0GYX635G9   Pending
#1250-45408080625715   mirror Volcanic Ash    B0CBS4LKXJ   Pending
#1250-45408080396339   mirror Black           B0FVSMZC4W   Pending
```

AutoDS picked them up, just not within the window I checked. **The in-place rewrite was never
proven dead — it was proven slow, and I called it dead too early.** It stays rejected, but for the
reason that actually holds: it rewrites the customer's own order, so their order-status page stops
matching their confirmation email. That is the same display objection that ruled out Cart
Transform, and it does not depend on timing.

The lesson is narrower than "AutoDS is unpredictable": **a negative result from a single read,
minutes after an action, is not a negative result.** Both of the conclusions I drew that way needed
a second look.

## The double-buy is real, and it took one hour to appear

Because AutoDS had read `#1250`'s rewrite lines *and* `#1251`, the account briefly held **two
pending copies of the same basket** — the same three ASINs, twice, for one customer:

```
#1250-...  B0GYX635G9 + B0CBS4LKXJ + B0FVSMZC4W   Pending   <- rewrite leftovers
#1251-...  B0GYX635G9 + B0CBS4LKXJ + B0FVSMZC4W   Pending   <- internal order
```

With Automatic orders ON, that is $34.97 spent twice and two parcels to one customer. It arose
from a *test*, not from the production design — but it is exactly the failure the design doc warns
about, and it appeared without anyone doing anything wrong on purpose.

All seven `#1250` legging lines are now `Canceled`. Only `#1251` is live.

**This is the argument for the alert, not a reason to trust the tags.** The guard in
`create_internal_order.py` (refuse if an internal order already exists for the source) would not
have caught this one, because the duplicate came from the *customer* order, not a second internal
order. Unmapping `8057659490355` is what closes that path.

## The cost nobody had priced: $194.85 of fake revenue, per order

`#1251` was created `financialStatus: PAID` with a total of **$194.85** — three lines at the
$64.95 retail price.

Shopify's native reports do not filter on tags. `exclude-from-reporting` is a convention that
*our* queries honour; Total Sales in the admin does not. So every internal order inflates the
store's headline revenue by roughly the retail value of the basket, and at one internal order per
bundle sale that is not a rounding error.

**And it cannot simply be zeroed.** AutoDS shows `Profit $53.01 / $48.01 / $53.01` against those
retail prices, and the account has a **Maximum Loss** guard configured in Supplier Settings. An
internal order priced at $0 would read as a total loss on every line and may well be refused. The
retail price is doing work.

So this is a genuine open decision, not a tidy-up:

1. **Price the internal order at supplier cost.** Honest-ish margin, much smaller pollution, but
   still non-zero and still needs the loss guard checked.
2. **Cancel the internal order once AutoDS has purchased.** Cancelled orders drop out of sales.
   Risks AutoDS cancelling the purchase in sympathy; needs testing.
3. **Accept it and never read the native reports.** Already partly true — AOV is read through
   tag-filtered queries because of Trybe and test orders. The risk is a human opening Shopify
   admin and believing the number.

None of these is obviously right, and the choice should be made before the second internal order,
not the two-hundredth.

## Housekeeping found on the way

- The singles mirror product still carries the Shopify tag `autods-mapping-pending`, although it
  was mapped on 2026-11-18 and is demonstrably resolving ASINs. The pack product correctly reads
  `autods-mapped-2026-11-17`. Cosmetic, but it is the kind of stale flag that gets believed later.
- `#1250` is **cancelled** in Shopify (`cancelledAt 2026-11-19T01:03:24Z`), which is why it cannot
  be edited. The earlier "clear and restore" is therefore moot: the whole order is void, and its
  rewrite lines are inert.
- `internal_order.py`'s docstring still says the singles mirror does not exist and that only 28.8%
  of baskets can be planned. The mirror exists, the module loads it, and this test routed two
  singles through it. The docstring is stale.

## What is proven, and what is not

| | |
|---|---|
| AutoDS reads an internal order | **proven** |
| It maps mirror singles to the right ASINs | **proven** (2 of 2) |
| It maps a pack variant to the right pack ASIN | **proven** |
| Cost matches BASKET-BOOK | **proven** ($34.97) |
| Customer order untouched | **proven** (`#1250` never edited for this test) |
| AutoDS will actually *buy* from it | **not tested** — Automatic orders is OFF |
| Tracking can be copied back to the customer order | **not built** |
| Reporting exclusion | **not solved** — see $194.85 above |

The next real step is not more building. It is deciding the pricing question, then turning
Automatic orders on for exactly one internal order and watching what it buys.
