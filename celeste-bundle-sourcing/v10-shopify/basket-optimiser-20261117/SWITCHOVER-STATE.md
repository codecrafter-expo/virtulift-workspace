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

## Test B, and a mitigation that did not work (2026-11-19)

`#1253` (keitamory9923@gmail.com) was placed with the watcher already running
armed at a 20-second poll. It worked exactly as production would:

    05:12:48Z  order placed
    05:13:13   watcher detects it, plans 3 lines
    05:13:26   REWRITTEN          - 38 seconds from checkout

    6 originals -> quantity 0
    + Black / 2XL                                   CLX-V10-S1-BK-2XL
    + 2 Pair  Carbon x2 / 2XL                       CLX-V10-P2-CB-2XL
    + 3 Pair  Black + Evening Red + Grass Grey Green CLX-V10-P3-BKERGG-2XL
    total $0.00, outstanding $0.00, tagged v10-rewritten

**The 20-second poll did NOT keep the original lines out of AutoDS.** AutoDS
imported them anyway, as `BUY N/A - Add Product` against 8057659490355, despite
the rewrite landing 38 seconds after checkout. So either AutoDS captured the
order within that window, or it imports zero-quantity lines regardless - and it
does not matter which, because neither is something polling faster can fix. A
webhook would not reliably fix it either if the cause is the second one.

The conclusion to work from: **the customer's original lines will appear in
AutoDS, and that is permanent.** They are inert - no ASIN, no supplier, Auto
Order cannot action them - so this is clutter in the Orders list, not a
fulfilment risk. The protection is the unmapping, which is working, not the
timing.

The faster poll is still worth keeping for its own sake: it shortens the gap
between a customer paying and the order being correct, which matters if anyone
looks at the order in between.

Also unresolved, consistent across #1250, #1252 and #1253: AutoDS imports the
original lines promptly but has not yet re-read any of the three orders to pick
up their rewritten lines. Until it does, nothing is buyable from these orders at
all. That re-read delay is the thing to watch before arming Auto Order.

### The re-read does happen - checked again 25 minutes later

Re-reading the Orders tab resolved the open question, and in the right
direction. All three of #1253's rewritten lines are in AutoDS, mapped, priced
and actionable:

    Pending  Black, 2XL                                 B0CBS17C2D   $8.99
    Pending  2 Pair  Carbon x2, 2XL                     B0GYX635G9  $14.99
    Pending  3 Pair  Black + Evening Red + Grass Grey   B0F9P1PGLD  $17.99
                                                              total  $41.97

$41.97 is the planned cost to the cent. #1252's two rewritten lines
(`CLX-V10-P2-CB-2XL`, `CLX-V10-P4-BKVACBER-2XL`) and #1250's three are there
too, so this is the behaviour, not a one-off.

And the customer's original lines are better than "unbuyable" - they are
**Unmonitored**, with no ASIN and an "Add Product" prompt. Auto Order skips an
Unmonitored line; it does not try and fail. So the end state per order is
exactly what was wanted:

    4 original V10 lines   Unmonitored   no ASIN     <- ignored
    1 Package Protection   Unmonitored   no ASIN     <- ignored
    3 rewritten lines      Pending       mapped      <- bought

So the corrected timing picture, replacing what the entry above implies:

    seconds   AutoDS imports the customer's original lines (Unmonitored)
    38s       the watcher rewrites the Shopify order
    ~10-25m   AutoDS re-reads the edit and the rewritten lines appear Pending

The lag is in AutoDS's re-read, not in anything here, and it is not a problem:
nothing buyable exists until the correct lines land, and when they land they are
the only buyable lines on the order. The poll interval only controls how long
the Shopify order itself is wrong.

**This clears the last gate before Auto Order.** The remaining steps are the
owner's: the per-product Auto Order toggles on the five fulfilment products and
store-level Automatic orders.
