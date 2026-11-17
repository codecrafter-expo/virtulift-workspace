# V10 order-side basket optimiser

Built November 17, 2026. Analysis and tooling only — nothing was changed in AutoDS, Shopify or at
any supplier, and no order was placed.

**What it does.** Takes what a customer actually selected — offer tier, the colours they picked,
their size — and returns the cheapest set of supplier items that fills it *exactly*. Packs when
they fit, Walifrey singles as the floor.

**Coverage: 4,872 of 4,872 selectable orders resolve. Zero unfillable.**

| Tier | Colour sets | × 8 sizes | Orders |
|---|---:|---:|---:|
| B1G1F (2 pairs) | 21 | 8 | 168 |
| B2G2F (4 pairs) | 126 | 8 | 1,008 |
| B3G3F (6 pairs) | 462 | 8 | 3,696 |
| **Total** | | | **4,872** |

## The guarantee

Every one of the six Celeste colours has a Walifrey single at every size band, so **any**
combination the picker allows can always be bought. Packs are an optimisation layered on top, never
a dependency. That is what makes free colour choice safe: there is no selection a customer can make
that leaves fulfilment stuck.

Colour is **never** substituted. The basket always contains exactly the colours ordered. The only
substitutions are the two you already set: 7/8 always ships Full Length, and the per-colour size
cascade at 3XL/4XL.

## What it saves

| Tier | XS/S/M | L/XL | 2XL | 3XL | 4XL |
|---|---:|---:|---:|---:|---:|
| B1G1F | $1.52 | $1.61 | $2.04 | — | — |
| B2G2F | $4.65 | $5.00 | $6.03 | — | — |
| B3G3F | $8.51 | $9.16 | $10.82 | $0.17 | — |

Average saving per order vs buying all singles. **3,400 of 4,872 orders (70%) use at least one
pack.** Aggregate saving if every combination were ordered once: $29,318.

**3XL and 4XL get almost nothing**, because Leafigure and CHRLEISURE stop at XX-Large. At 3XL only
the four LZYVOO 6-packs exist, so just 4 of 462 six-pair orders find one (worth $18.55 each when
they hit). At 4XL no pack exists at all and every order is singles. That is a supplier limit, not a
tooling one.

## Operational shape

| | |
|---|---|
| Single-brand baskets | 2,815 of 4,872 (58%) |
| Orders touching an AutoDS ON HOLD ASIN | 792 |
| Orders with a size substitution | 1,074 |
| Line items per basket | 1 to 6 |

The optimiser breaks cost ties toward **fewer line items, then fewer brands**, so it already prefers
a single-brand basket where one costs the same. If you want single-brand *enforced*, that is a
one-line change in `cheapest()` — and it is nearly free, since single-brand routes averaged a higher
saving than mixed ones in the earlier economics run.

## Use

Per order:

```bash
python -I resolve_basket.py --tier 3 --size 2XL --colours "Black,Black,Hot Fudge,Hot Fudge,Volcanic Ash,Carbon"
```

```
  1x  2x Hot Fudge               B0GYX8RC76   $14.99  Leafigure
  1x  Black + Carbon             B0DG2NGFBJ   $14.99  Leafigure
  1x  Black + Volcanic Ash       B0DG2DSY4Z   $14.99  Leafigure

  total $44.97   (all singles $57.94, saving $12.97)
  3 line item(s), brand(s): Leafigure
```

Or look the order up in `BASKET-BOOK.csv`, which has all 4,872 precomputed. Rebuild it with
`python -I resolve_basket.py --build`.

The output flags two things that need a human eye: `SIZE SUBSTITUTED` when a colour drops a band at
3XL/4XL, and `ON HOLD` when a basket contains one of the three ASINs AutoDS is currently holding
(`B0FVSL6RXW`, `B0FVSNPY34`, `B0FVSL7S5H`).

## How this sits against AutoDS

The November 17 AutoDS connection maps each of the 96 Shopify variants to one Walifrey single. That
is the **fallback path**, and it stays correct and working on its own — if the optimiser is never
used, orders still fulfil, just at singles cost.

This optimiser is a **step before** purchasing. AutoDS cannot do it: it has no order-level view and
cannot decide to buy one 4-pack plus one 2-pack for a six-pair bundle. So the basket has to be
bought outside AutoDS auto-order, or fed in as a purchase instruction. **Auto Order should stay off
while both paths exist**, or AutoDS will buy singles underneath you.

## Files

- `catalog.py` — the supplier catalogue: 98 ASINs across Walifrey singles (24), Leafigure 2-packs
  (30), CHRLEISURE 4-packs (20) and LZYVOO 6-packs (24), with per-size children and prices.
- `resolve_basket.py` — the optimiser. `--tier/--colours/--size` for one order, `--build` for the book.
- `BASKET-BOOK.csv` — all 4,872 orders precomputed, with basket, ASINs, cost, singles cost, saving,
  brands, line items, size-substitution and on-hold flags.

## Caveats

- **Prices are recorded observations, not checkout quotes.** Walifrey is AutoDS's live read
  (2026-11-17); Leafigure, CHRLEISURE and LZYVOO are the November 10–11 capture. Pack prices are
  assumed flat across sizes, which was only spot-checked. Re-verify before relying on the savings.
- **Delivery is unquoted** and a multi-item basket will not necessarily arrive as one parcel.
- **Two brands in one parcel means different fabric, shade and fit** — 42% of baskets. The
  single-brand column lets you avoid it.
- All pack items are Regular/ankle or Full Length. **Capri is excluded everywhere** and must never
  be substituted for 7/8.
- These supplier families are still `NOT_APPROVED` in `candidates.csv` on commercial grounds; that
  decision is untouched here.
