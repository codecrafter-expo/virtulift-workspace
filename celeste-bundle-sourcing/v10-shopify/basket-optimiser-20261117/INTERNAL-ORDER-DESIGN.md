# Delivering the basket to AutoDS: the internal order

Owner decision 2026-11-18: route baskets through a second, non-customer-facing Shopify order
rather than editing the customer's order.

**Status: planner built and verified, log-only. The singles fork below is now SOLVED — the mirror
product exists and every basket in the book routes. Nothing creates orders yet, and the 21 mirror
variants are not mapped in AutoDS yet.**

## Coverage after the mirror (2026-11-18)

| | |
|---|---|
| Distinct ASINs used across all 4,872 baskets | **97** |
| — of which pack ASINs | 76 |
| — of which single ASINs | 21 |
| Orders that cannot be routed | **0** |

Every basket in the book can now be delivered as an internal order. The order that previously came
back `complete: false` — `#1042`, needing a Walifrey Black 2XL alongside a 2-pack and a 3-pack —
now plans three internal lines and is complete.

The 97 total is a coincidence, not a match: `PACK-ASIN-TO-VARIANT.json` also holds 97, but 21 of
those pack ASINs are never chosen, mostly six-pack, which tracks with the six-pack being used in 3
of 4,872 orders.

## Why this is needed at all

AutoDS buys what is in a connected store's orders, mapping **one variant to one supplier item**.
It has no order-level view.

The customer's order holds one line per pair from `8057659490355`. There is no line that says
"one 4-pack", so AutoDS cannot buy one however well the pack products are mapped. Building and
mapping the pack products — all four, done — does not by itself put a pack in front of AutoDS.

So the basket is delivered as its own order:

```
customer order (untouched)          internal order (new)
  4x V10 Black / S / 7-8             1x CLX-V10-P4-FOUR1-S
  from 8057659490355                 from 8063827378227
         |                                   |
         |                          AutoDS buys B0H98GLJXT
         |                                   |
         +------ tracking copied back <------+
```

The customer's order is never edited: their record keeps saying they bought four pairs in the
colours they chose, which is what returns and refunds have to reconcile against.

## Verified on the screenshot order

A B2G2F cart of 4x Black, size S, 7/8 length — two lines paid, two at $0.00 — plans to exactly
one internal line:

```
source order      : #TEST-B2G2F-4BLACK-S
basket cost       : $24.99   saving $6.97
internal order    : COMPLETE - every line routable

   1x  4x Black   CLX-V10-P4-FOUR1-S   B0H98GLJXT
```

Which is the target: **1x 4x Black [B0H98GLJXT]**, one CHRLEISURE 4-pack, one AutoDS line order.
`screenshot-order.json` holds that payload so the result stays reproducible.

## The singles fork — the part that is not solved

**Only 28.8% of baskets are pure-pack.** The other **71.2%** contain at least one Walifrey single,
because most colour multisets do not decompose into packs alone.

| Basket shape | Orders | Share |
|---|---:|---:|
| Pure pack — internal order can fulfil it today | 1,405 | 28.8% |
| Pack + singles | 2,917 | 59.9% |
| Singles only | 550 | 11.3% |

Pure-pack baskets carry **$15,815 of the $38,782 saving — 40.8%**.

A single's ASIN is mapped on `8057659490355`, the **customer** product. That forks with no safe
third option:

- **Leave it mapped** → AutoDS buys singles from the customer's order *and* packs from the internal
  one. Every bundle bought twice.
- **Unmap it** → nothing buys the singles, and 71.2% of orders cannot be filled.

### The way out: a singles mirror product — BUILT

`gid://shopify/Product/8082323996723` — *UltraSculpt V10 - Single (supplier mirror)*, ACTIVE,
Online Store only, **21 variants**, `CONTINUE`, true per-band costs, verified by read-back.

**21, not 96.** It mirrors the *supplier*, not the customer product: length is not an option,
because every garment ships Full Length whatever the customer picked, so a 7/8 and a Full Length
pair of the same colour and band are the same purchase. Six colours by their real size bands is
the whole set.

Three ASINs are deliberately absent — Hot Fudge 3XL/4XL and Carbon 4XL, the ones AutoDS is holding.
The optimiser never routes to them, so a variant for one would be a SKU that looks buyable and is
not. Clear the hold in `catalog.py`, add the variant, re-run `build_singles_mirror_map.py`.

**Mapped in AutoDS 2026-11-18**, product `6afe3250a3d1b0e4d8a2e608`: 21 of 21, 21 distinct ASINs,
all in stock, zero Capri. `AUTODS-SINGLES-MIRROR-READBACK-20261118.csv` is the readback.

The Walifrey listing carries the **same Fit Type axis** as the others — 16 of its 57 variants are
Capri. None of the 21 targets is one.

Two checks that were worth running rather than assuming:

- **Prices match the catalogue exactly.** Unlike LZYVOO, whose six-pack prices had drifted $4.00–
  $4.60, every Walifrey price in `catalog.py` is still live-accurate.
- **The colour crosswalk is internally consistent**, and comes out as the owner originally
  specified: Hot Fudge → Brown, Volcanic Ash → Grey, Carbon → Blue, Evening Red → Red, Grass Grey
  Green → Green, Black → Black. Each Celeste colour resolves to exactly one supplier colour. This
  matters because the mirror's colour names are Celeste's renames, so the supplier labels look
  nothing alike and a human eye would not catch a swap.

#### The original problem, for the record

A second Shopify product carrying the same 96 colour/length/size variants, mapped in AutoDS to the
same Walifrey ASINs, **never published**, used only inside internal orders. Then `8057659490355` is
unmapped entirely and every purchase flows through internal orders — one route, no double-buy, no
split brain.

That is roughly a day's work of the same shape already done four times: create product, set
`CONTINUE` and costs, publish to Online Store only, map 96 variants in AutoDS, verify by read-back.

**Until it exists, `internal_order.plan()` returns `complete: false`** for any basket needing a
single, and names the ASINs. It does not silently emit a partial order — a partial internal order
would ship the customer two pairs out of six.

## What the planner emits

`internal_order.py` builds `orderCreate` variables and prints them. It sends nothing.

| Field | Value | Why |
|---|---|---|
| `lineItems` | pack variants, merged by variant | what AutoDS will buy |
| `shippingAddress` | copied from the customer order | AutoDS ships direct to the customer |
| `tags` | `internal-fulfilment`, `exclude-from-reporting`, `for-order-<name>` | keeps it out of revenue, AOV and conversion, the same discipline already used for Trybe and test orders |
| `note` | states plainly it is not a customer sale | so a human reading the order in admin is not misled |
| `options.sendReceipt` | `false` | the customer must not receive a second receipt |
| `options.sendFulfillmentReceipt` | `false` | nor a second shipping notice |
| `options.inventoryBehaviour` | `BYPASS` | the pack products are not real stock |

The customer's order is separately tagged `internal-order-pending` so the pairing is visible from
either side.

## Open decisions

1. **Build the singles mirror product?** Without it this route covers 28.8% of orders and 40.8% of
   the saving. With it, all of it.
2. **Auto Order stays ON until the switchover**, then goes off in the same change that first lets
   the internal orders buy. Both running at once means paying twice.
3. **Analytics exclusion must be in place before the first internal order**, not after, or the tags
   are retrospective and the reporting is already wrong.

## Files

- `internal_order.py` — the planner. Log-only.
- `build_pack_variant_map.py` / `PACK-ASIN-TO-VARIANT.json` — ASIN to Shopify pack variant, joined
  on ASIN rather than index, 97 ASINs, no gaps.
- `PACK-VARIANT-IDS.csv` — SKU to variant id, read from the live store 2026-11-18.
- `screenshot-order.json` — the worked B2G2F example above.
