# Implementing cheapest-basket fulfilment without changing the storefront

How to run the basket optimiser against real orders while leaving the product page, cart and
checkout exactly as they are today.

## The constraint that decides the design

**AutoDS maps one Shopify variant to one supplier item, per order line.** It has no view of the
order as a whole, so it cannot look at six lines and decide to buy one 4-pack plus one 2-pack.

The V10 PDP puts **six separate lines in the order**, one per pair, each a real variant. That is
correct and is what makes per-variant mapping work — but it also means the order never contains a
"pack" line for AutoDS to buy.

So there are only two ways to get pack pricing:

1. Change the order so it contains pack lines. **Rejected** — that means changing the PDP or editing
   the order after the customer placed it, and you asked for neither.
2. Leave the order alone and move the *buying decision* out of AutoDS. **This is the design below.**

No amount of Shopify configuration changes point 1. It is a limit of AutoDS's model, not a setting.

## What stays untouched

- The product page, its colour picker, offer toggle and Add to Bag
- The cart and checkout, including the six-line display and the free-pair presentation
- The 96 V10 variants, their prices, options and SKUs
- The discount Function and the `$159.95` / `$114.95` / `$64.95` totals
- The 96 AutoDS mappings connected on November 17

## Architecture

```
customer → PDP (unchanged) → cart (unchanged) → checkout (unchanged)
                                                      │
                                                      ▼
                                            Shopify order: 6 lines
                                                      │
                                   orders/create webhook
                                                      │
                                                      ▼
                                      order_to_basket.py  ──► cheapest basket
                                                      │
                     ┌────────────────────────────────┴───────────────┐
                     ▼                                                ▼
        order metafield celeste.fulfilment_basket          order tags (v10-bundle,
        (the purchase instruction)                          basket-ok / review / error)
                     │
                     ▼
              purchasing step reads tagged orders and buys
                     │
                     ▼
              fulfil the Shopify order with tracking
```

The order is never modified. The basket is written **onto** it as a metafield — invisible to the
customer, visible in admin, queryable by API.

## Step 1 — Shopify backend setup

**a. Create the order metafield definition.**

| | |
|---|---|
| Owner type | Order |
| Namespace | `celeste` |
| Key | `fulfilment_basket` |
| Type | `json` |
| Access | Admin only (no Storefront read) |

It holds the full decision for the order: every bundle, the exact ASINs and quantities to buy, the
cost, the saving, and any review flags. The shape is whatever `order_to_basket.decide()` returns.

**b. Agree the order tags.** These are what the purchasing step filters on:

| Tag | Meaning |
|---|---|
| `v10-bundle` | order contains at least one V10 bundle |
| `basket-ok` | every bundle resolved cleanly — safe to buy |
| `basket-review` | resolved, but a human should look: fabric mix, held ASIN, or a size substitution |
| `basket-error` | could not resolve — pairs disagree on size/tier, or the count is wrong |
| `basket-partial` | order also contains non-V10 lines to fulfil normally |

**c. Subscribe to the `orders/create` webhook** and run `order_to_basket.decide(order)` on the
payload, then write the metafield and tags. Use `orders/updated` too if orders can be edited.

Nothing here is customer-visible and nothing blocks checkout — if the webhook fails, the order is
still a normal order and the AutoDS fallback below still works.

## Step 2 — AutoDS configuration

- **Keep the 96 mappings.** They are correct and verified.
- **Auto Order must stay OFF for V10.** If it is on, AutoDS buys six singles underneath you while
  the optimiser also buys the basket — you pay twice.
- Stock and Price Monitoring: leave off for now. They would sync singles pricing, which is not what
  you are paying once baskets are in use.

The mappings then serve as a **documented fallback**: if the optimiser is ever down or a basket
cannot be bought, switching Auto Order on gives correct fulfilment at singles cost. That is a clean
degradation, and it is why the mapping work was not wasted.

## Step 3 — The purchasing step

Read orders tagged `v10-bundle` + `basket-ok`, buy exactly what the metafield lists, then write the
supplier order IDs back into the metafield and fulfil the Shopify order with tracking.

Orders tagged `basket-review` go to a person first. Orders tagged `basket-error` always do.

**No purchasing is automated by this repo.** `order_to_basket.py` decides and records; it buys
nothing.

## Correctness rules that are easy to get wrong

1. **Group by `_clx_v10_bundle`, not by order.** One order can hold two bundles, or a bundle plus a
   belt bag. The resolver groups on that property and lists anything else under `unmatchedLines`.
2. **Free pairs are real garments.** Three lines sit at `$0.00` in a B3G3F order. They still ship, so
   all six are in the basket. Counting only the paid lines would under-buy by half.
3. **Never key on SKU.** V10 SKUs collide across 16 products in this store. The resolver keys on
   `variant_id` and refuses anything outside product `8057659490355`.
4. **Length never affects the basket** — everything ships Full Length — but it does identify the
   variant, so do not discard it when reading options.
5. **Size comes from the pairs, not the order.** All pairs in a bundle share one size; the resolver
   rejects a bundle where they disagree rather than guessing.
6. **Substitution is a fallback, never a saving.** The optimiser ranks by fewest garments shipped a
   band small, then price, so it will not downgrade fit to get a cheaper basket.

## Failure modes

| Failure | Behaviour | Action |
|---|---|---|
| Webhook misses an order | No metafield, no tags | Backfill: re-run `decide()` over recent orders |
| Basket ASIN out of stock at Amazon | Not detected here | Fall back to singles for that bundle — the floor always exists |
| Optimiser unavailable | Orders arrive untagged | Turn AutoDS Auto Order on; you get singles at full cost |
| Pairs disagree on size/tier | `basket-error` | Human resolves; do not auto-buy |
| Supplier price moved | Saving figures stale | Re-run `resolve_basket.py --build` and re-check |

## What not to do

- **Do not edit orders to swap in pack lines.** It rewrites the customer's record, can trigger
  notification emails, and destroys the audit trail between what was sold and what was bought.
- **Do not create pack products and map them in AutoDS** expecting it to pick them up. The order
  will not contain them.
- **Do not re-import `AUTODS-CONNECT.csv`.** It keys on `VariantSKU`, which is ambiguous across 16
  products. The mapping already in place was done through the UI and binds to variant IDs.
- **Do not turn on Auto Order** while the optimiser is also buying.

## Build order

1. Create the metafield definition and agree the tags — no code, do it first so there is somewhere
   to write.
2. Stand up the `orders/create` consumer calling `order_to_basket.decide()`, writing metafield +
   tags. Run it in **log-only mode** against live orders for a week and compare what it says to what
   you would have bought.
3. Only then start buying from it, starting with `basket-ok` orders at XS–2XL, which are the
   highest-saving and lowest-risk.
4. Add the supplier-order-ID writeback and Shopify fulfilment last.

Keep Auto Order off throughout.

## Files

- `order_to_basket.py` — takes an `orders/create` payload, returns the decision and the tags.
  `python -I order_to_basket.py sample-order.json` runs the worked example.
- `sample-order.json` — a six-line B3G3F order at 2XL plus an unrelated line, for testing.
- `resolve_basket.py` / `catalog.py` — the optimiser and supplier catalogue. **This is the source of
  truth**; call it rather than matching strings against the CSV.
- `BASKET-BOOK.csv` — all 4,872 precomputed decisions. Use it for analysis, costing and audit, not
  as the runtime lookup.
