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

**a. The order metafield definition — CREATED 2026-11-17.**

| | |
|---|---|
| ID | `gid://shopify/MetafieldDefinition/428609372211` |
| Owner type | `ORDER` |
| Namespace / key | `celeste` / `fulfilment_basket` |
| Type | `json` |
| Admin access | `PUBLIC_READ_WRITE` — so the webhook consumer, which is a different app, can write it |
| Storefront access | `NONE` |
| Customer account access | `NONE` |
| Pinned | yes, position 1 — shows on the order page in admin |

Verified by a read-back: it exists, is pinned, and is not exposed to the storefront or to customer
accounts. `metafieldsCount` was 0 at creation, as expected.

It holds the full decision for the order: every group, the exact ASINs and quantities to buy, the
cost, the saving, and any substitution. The shape is whatever `order_to_basket.decide()` returns —
about 1 KB for a six-pair order, far inside the 10 MB request limit.

**b. The order tags — nothing to create.** Shopify order tags are free-form strings that come into
existence the moment they are applied; there is no tag object to set up in advance. The only thing
that matters is keeping to one vocabulary, which `order_to_basket.tags_for()` enforces.

Every order that resolves is buyable — **there is no review gate and no error state**. The extra
tags describe the order; they do not hold it up.

| Tag | Meaning |
|---|---|
| `v10-bundle` | order contains at least one V10 garment |
| `basket-ok` | always set alongside `v10-bundle` — safe to buy |
| `basket-substituted` | at least one garment ships a band small (3XL/4XL only) |
| `basket-fabric-mix` | parcel contains both fabric blends |
| `basket-partial` | order also contains non-V10 lines to fulfil normally |

**c. Subscribe to the `orders/create` webhook** and run `order_to_basket.decide(order)` on the
payload, then write the metafield and tags. Use `orders/updated` too if orders can be edited.

Nothing here is customer-visible and nothing blocks checkout — if the webhook fails, the order is
still a normal order and the AutoDS fallback below still works.

## Step 2 — AutoDS configuration

> **Checked 2026-11-17 — Auto Order is currently ON.** On Settings → Supplier Settings → Amazon US →
> Orders, both *Automatic orders* and *Process orders using the "Fulfilled by AutoDS" service* are
> enabled. An earlier draft of this document asserted it was off; that was an assumption, not a
> reading.
>
> **Nothing has been double-bought.** The AutoDS order list holds zero V10.0 orders — the most
> recent order of any kind is November 14, and the V10 mapping was connected on November 17. The
> exposure is forward-looking only.
>
> **Leave it on for now.** With Auto Order on and no consumer built yet, a V10 order fulfils
> automatically at singles cost, which is correct, just not cheapest. Turning it off today would
> leave V10 orders needing manual fulfilment. Switch it off **in the same change** that starts the
> optimiser buying, never before.

- **Keep the 96 mappings.** They are correct and verified.
- **Auto Order must be OFF before the optimiser buys.** If both are running, AutoDS buys six singles
  underneath you while the optimiser also buys the basket — you pay twice.
- Stock and Price Monitoring: leave off for now. They would sync singles pricing, which is not what
  you are paying once baskets are in use.

The mappings then serve as a **documented fallback**: if the optimiser is ever down or a basket
cannot be bought, switching Auto Order on gives correct fulfilment at singles cost. That is a clean
degradation, and it is why the mapping work was not wasted.

## Step 3 — The purchasing step

Read orders tagged `v10-bundle`, buy exactly what the metafield lists, then write the supplier order
IDs back into the metafield and fulfil the Shopify order with tracking. **No order needs a human
first.**

**No purchasing is automated by this repo.** `order_to_basket.py` decides and records; it buys
nothing.

## Why no order can need review, and none can error

**Substitution is a committed policy, not an exception.** Where the supplier cannot deliver the size
ordered, the cascade steps down — 3XL to XX-Large, 4XL to 3X-Large then XX-Large — and the order is
bought. The substitution is recorded on the order and tagged, never queued.

**Sizes the supplier cannot deliver are removed from routing, not flagged.** `catalog.UNAVAILABLE`
holds ASINs that must not be bought — currently the three AutoDS is holding (`B0FVSL6RXW` Brown
3X-Large, `B0FVSNPY34` Brown 4X-Large, `B0FVSL7S5H` Blue 4X-Large). The cascade skips them, so a
Hot Fudge 4XL order routes to an XX-Large 2-pack instead of stalling. Clear an entry the moment
AutoDS releases it and rebuild; routing returns to the true size by itself.

This also turned out **cheaper**: substituting around the held sizes opens up packs that singles
could not use. Pack usage went from 81% to 87% of orders and the aggregate saving from $32,722 to
$35,282.

**`basket-error` has been removed, because the resolver no longer has a way to fail:**

| Former error | Now |
|---|---|
| Pairs disagree on size | Bundle splits into one group per size, each independently optimal |
| Pairs disagree on tier | Tier is ignored for routing; only the garments present matter |
| Wrong pair count for the tier | Any count resolves — 5 pairs, or 7, build the same way |
| Line has no bundle property | Grouped as `unbundled` by its own size and bought normally |
| Merged line with quantity 2 | Quantity is expanded into garments |

The floor underneath all of it: Walifrey singles exist for all six colours at every size band, so a
basket always exists. Packs are an optimisation layered on top, never a dependency.

Verified against five degenerate orders — five pairs left after a cart edit, one bundle holding two
sizes, an unbundled line, a merged quantity-2 line, and two bundles in one order. All five resolved
and tagged `basket-ok`.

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
| Basket ASIN out of stock at Amazon | Not detected here | Add it to `catalog.UNAVAILABLE` and rebuild; the cascade routes around it |
| Optimiser unavailable | Orders arrive untagged | Leave AutoDS Auto Order on (it already is); you get singles at full cost |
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

1. ~~Create the metafield definition~~ **done** — `gid://shopify/MetafieldDefinition/428609372211`.
   Tags need no creation.
2. Stand up the `orders/create` consumer calling `order_to_basket.decide()`, writing metafield +
   tags. Run it in **log-only mode** against live orders for a week and compare what it says to what
   you would have bought.
3. Only then start buying from it. Every order is buyable, so there is no queue to work through;
   XS–2XL carry the largest savings and no substitutions at all.
4. Add the supplier-order-ID writeback and Shopify fulfilment last.

Auto Order stays **on** through phases 1 and 2, so orders keep fulfilling while the consumer only
logs. It must be switched **off** in the same change that first lets the optimiser buy.

## Files

- `order_to_basket.py` — takes an `orders/create` payload, returns the decision and the tags.
  `python -I order_to_basket.py sample-order.json` runs the worked example.
- `write_to_shopify.py` — builds the two mutations that record a decision on an order
  (`metafieldsSet` then `tagsAdd`). It prints them; it does not send them.
- `sample-order.json` — a six-line B3G3F order at 2XL plus an unrelated line, for testing.
- `resolve_basket.py` / `catalog.py` — the optimiser and supplier catalogue. **This is the source of
  truth**; call it rather than matching strings against the CSV.
- `BASKET-BOOK.csv` — all 4,872 precomputed decisions. Use it for analysis, costing and audit, not
  as the runtime lookup.
