# Rewriting the customer order in place: one order, no double counting

Owner direction 2026-11-18: keep **one** Shopify order per customer order. Rewrite its line items
to be the supplier basket before AutoDS reads it, rather than creating a second internal order.

**Status: planner built and verified against the book, log-only. Nothing has been committed to a
real order. One dependency is untested and decides whether this works at all — see *The one thing
that has to be tested*.**

## What it does

```
before   4 lines   1x Black 3XL · 1x Volcanic Ash 3XL · 2x Carbon 3XL      $114.95
after    3 lines   1x Black single · 1x Volcanic Ash single · 1x Carbon 2-pack
                   $34.97 to buy instead of $39.96
```

Exactly the shape asked for: the 2-pair Carbon becomes **one** line, Black and Volcanic Ash stay
as their own lines. AutoDS then reads a single order whose lines are already the right things to
buy.

Nothing is double counted because nothing is duplicated. There is no second order to tag, exclude
from revenue, or reconcile.

## The mechanism, verified against the live API

Shopify's order-editing mutations all exist and do what this needs:

| Step | Mutation | Note |
|---|---|---|
| 1 | `orderEditBegin` | opens a calculated-order session |
| 2 | `orderEditSetQuantity` → 0 | per original V10 line |
| 3 | `orderEditAddVariant` | per basket item, `allowDuplicates: true` |
| 4 | `orderEditAddLineItemDiscount` | per added line, to hold the total |
| 5 | `orderEditCommit` | `notifyCustomer: false` |

Two constraints straight from Shopify's own documentation on these mutations:

- **"You can only edit unfulfilled line items."** Fine — the rewrite runs on `orders/create`,
  before anything is fulfilled. It becomes impossible once AutoDS has fulfilled the order, which
  is another reason the ordering matters.
- **"If an edit changes the total order value, then the customer might need to pay a balance or
  receive a refund."** Which is why the money below is reproduced exactly rather than approximately.

Setting a quantity to zero **does not delete the line** — Shopify keeps it as a zero-quantity item.
That matters: the customer's original selection stays on the order as the record of what was sold.

## BASKET-BOOK.csv is the authority

The basket is **read** from the committed book, keyed on `(Tier, Size, ColourSet)` — not recomputed
at order time. The book is the artefact that was reviewed; computing fresh would let a catalogue
edit silently change what ships.

The live optimiser is still run as a guard, and **if the two disagree the rewrite is refused**. A
disagreement means the book is stale relative to the catalogue, and at that point neither answer is
trustworthy, so the right move is to stop rather than pick one.

## The money

The added lines are discounted to reproduce **exactly** the net the customer already paid for the
removed lines, to the cent, with the last line absorbing the rounding remainder.

```
customer paid for the removed lines : $114.95
  1x Black single        charge $38.31
  1x Volcanic Ash single charge $38.31
  1x Carbon 2-pack       charge $38.33
  added lines total      $114.95   matches to the cent
```

**The automatic bundle discount does not survive the edit.** The pack and mirror products are not
in the offer collection, so no automatic discount applies to them — confirmed earlier with
`draftOrderCalculate`, which returned `platformDiscounts: []` for every pack product. Every dollar
therefore has to come from the explicit per-line discounts computed here, which is why the planner
asserts the split reconciles instead of trusting it.

## The one thing that has to be tested

**Does AutoDS re-read an order after a Shopify order edit?**

Everything here depends on it and it cannot be settled by reading documentation:

- If AutoDS ingests orders *after* the rewrite lands, it sees the correct lines and buys the basket.
  The design works.
- If AutoDS has already ingested the order and does not re-sync edits, it will act on what it saw
  first — which is either nothing (if `8057659490355` is unmapped) or six singles (if it is not).

There is also a **race**: the `orders/create` webhook fires within seconds, and AutoDS polls on its
own schedule. The rewrite will usually win, but "usually" is not a fulfilment strategy.

The way to settle both: place one real test order, let the rewrite run, and watch what AutoDS does.
That is a single cheap experiment and it answers the whole question.

## What still has to change regardless

**`8057659490355` must still be unmapped in AutoDS.** If it stays mapped, AutoDS can buy singles
off the original lines in the window before the rewrite commits. Unmapping removes that race
entirely — the original lines are simply unbuyable, so only the rewritten lines can be acted on.

**Auto Order stays ON.** AutoDS is still the buyer; it just reads different lines. (This corrects
what the earlier methodology said about switching Auto Order off, which belonged to the abandoned
"middleware buys from Amazon directly" design.)

## What this costs — the honest list

**Product-level analytics move.** The order total stays $114.95, so revenue, AOV and conversion are
untouched. But that revenue is now attributed to *Single (supplier mirror)* and *2 Pair Fixed Pack*
instead of the V10 product. Best-seller and product-performance reports will be wrong for the V10
line unless they are read through the zero-quantity original lines or an order tag.

**Returns and refunds get harder.** The live order says the customer bought a 2-pack. Refunding one
pair of a two-pair line is awkward, and the person doing it has to understand why the order looks
like that. The zero-quantity original lines soften this — the record of what was actually sold is
still there — but it is not as clean as an untouched order.

**The customer can see the edit.** Their order status page reflects the current lines, and it will
no longer match the confirmation email they already received. `notifyCustomer: false` stops a second
email; it does not stop them looking.

**Mitigation worth considering:** rename the mirror and pack products to customer-facing names —
*UltraSculpt™ Leggings* rather than *Single (supplier mirror)* — so a rewritten order still reads
like leggings to anyone looking at it. That is a one-line change per product and it removes most of
the confusion, at the cost of making the internal products harder to spot in admin.

## Against the internal-order route

| | Rewrite in place | Internal order |
|---|---|---|
| Shopify orders per sale | **1** | 2 |
| Double counting risk | **none** | needs tag discipline |
| Customer's order record | rewritten, original kept at qty 0 | **untouched** |
| Product-level analytics | moves to pack/mirror products | **clean** |
| Returns and refunds | awkward | **straightforward** |
| Depends on AutoDS re-reading edits | **yes — untested** | no |
| Must unmap `8057659490355` | yes | yes |

The rewrite wins decisively on the thing the owner cares about — one order, nothing double counted.
It loses on reversibility and on how the order reads to a human. Both routes need the same unmapping
and both are blocked behind the same untested AutoDS behaviour, so the test below is worth running
before committing to either.

## Next steps, in order

1. **Test the AutoDS re-read.** One real order, rewrite it, watch AutoDS. This gates everything.
2. Decide whether to rename the mirror and pack products to customer-facing titles.
3. Run the rewrite in log-only against live orders for a week and compare its chosen basket to what
   Auto Order actually bought.
4. Only then: unmap `8057659490355` and let the rewrite commit for real.

## Files

- `order_rewrite.py` — the planner. Reads the book, guards against disagreement, emits the mutation
  sequence. Sends nothing.
- `example-b2g2f-3xl.json` — the worked example above (the owner's own book row).
- `screenshot-order.json` — the 4x Black B2G2F cart, which rewrites to a single 4-pack line.
