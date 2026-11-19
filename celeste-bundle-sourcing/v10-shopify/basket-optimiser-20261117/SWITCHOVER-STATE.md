# Where the V10 fulfilment switchover stands, 2026-11-19

## Done

**Shopify.** Five fulfilment products carry 248 variants between them, named the
way a customer should see them, sized XS-4XL like the real product, each with its
colour's photo and a SKU that agrees with its own title.

    mirror   48      2 Pair   80      3 Pair   56
    4 Pair   32      6 Pair   32          =   248

**AutoDS.** All 248 mapped and verified by readback against the catalogue -
not by trusting the import job, which reported "Completed" for 56 rows that
included a wrong one.

    mirror  48/48   2 Pair 80/80   3 Pair 56/56   4 Pair 32/32   6 Pair 32/32

**The customer product `8057659490355` is UNTRACKED** (owner, 2026-11-19). It
can no longer buy anything. That closes the double-buy: on 2026-11-19 AutoDS
briefly held two pending copies of the same basket, once from `#1250`'s
rewritten lines and once from internal order `#1251`.

**`watch_orders.py`** polls for paid, uncancelled, un-rewritten V10 orders and
rewrites each from `BASKET-BOOK.csv`. Dry-run clean. Not armed.

## The risk that just changed

Unmapping the customer product removed the fallback. Before today a V10 order
that nothing rewrote would still have been bought as four singles - expensive,
but shipped. Now an order that nothing rewrites results in **nothing being
bought, and nothing complaining**: the order looks normal, AutoDS has no line
for it, and the first symptom is a customer asking where their leggings are.

So the staleness alert is no longer a nicety. `watch_orders.py --alert-after 6`
prints paid orders older than six hours with no rewrite; it needs wiring to
something that actually reaches a human before this is left running.

## To arm, in order

1. Turn **Auto Order ON** for the five fulfilment products. All five currently
   have it OFF at product level, so even with the store-level setting on they
   would not buy.
2. Turn the store-level **Automatic orders** ON (Settings -> Supplier Settings ->
   Orders). It is OFF today.
3. Start `python watch_orders.py --send --every 300`.
4. Put **one real order** through and check AutoDS bought the packs. Do not skip
   this: every assumption checked today that had not been tested turned out to
   be wrong in some detail - the phantom 4X-Large, the newest-first sort, the
   UTC age, the Escape key.

## Still open

- **Tracking copy-back is not built.** AutoDS writes tracking to the order it
  bought from, which is now the rewritten customer order, so this may need
  nothing at all - but it is unverified.
- `PACK-ASIN-TO-VARIANT.json` and `SINGLES-ASIN-TO-VARIANT.json` still hold the
  pre-rename SKUs. The rewrite adds by variant id so this is cosmetic, but the
  planner prints stale SKUs until they are regenerated.
- AutoDS still flags 3 Pair / Black x3 / 4XL as ON HOLD although B0F1XLKBXN is
  in stock on Amazon. Nothing routes there today.
