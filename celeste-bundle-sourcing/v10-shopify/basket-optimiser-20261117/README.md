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
substitutions are the two you set: 7/8 always ships Full Length, and the size cascade below.

## Size cascade (owner rule, applied to every supplier)

Use the size ordered when the supplier has it. Otherwise step down:

- **3XL** → 3X-Large if available, else **XX-Large**
- **4XL** → 4X-Large if available, else **3X-Large**, else **XX-Large**

This now applies to **packs as well as singles**. Previously the packs simply vanished above 2XL,
which is why those sizes saved nothing; cascading them down unlocks the 2-packs and 4-packs at
3XL/4XL.

**Substitution is a fallback, never a saving.** The optimiser ranks baskets by *fewest garments
shipped below the size ordered* first, and only then by price. So a 4XL all-Black order takes six
true 4X-Large singles at $59.94 rather than a 3X-Large 6-pack at $41.39 — the cheaper basket would
have put six garments a band small. Where fit is equal the cheaper basket wins: a 3XL order of
2 × Volcanic Ash takes the XX-Large 2-pack at $14.99 over two XX-Large singles at $19.98, because
Volcanic Ash has no 3X-Large single either way.

**Verified invariant: zero substituted garments at XS, S, M, L, XL and 2XL** — the cascade can only
fire at 3XL and 4XL, where the supplier genuinely lacks the size.

## What it saves

| Tier | XS/S/M | L/XL | 2XL | 3XL | 4XL |
|---|---:|---:|---:|---:|---:|
| B1G1F | $1.52 | $1.61 | $2.04 | $0.95 | $0.71 |
| B2G2F | $4.65 | $5.00 | $6.03 | $3.49 | $2.61 |
| B3G3F | $8.51 | $9.16 | $10.82 | $6.54 | $4.80 |

Average saving per order vs buying all singles. **4,242 of 4,872 orders (87%) use at least one
pack.** Aggregate saving if every combination were ordered once: **$35,282**.

Cascading packs down a band, and routing around sizes the supplier cannot deliver, lifted 3XL and
4XL from nearly nothing: at the six-pair tier, 3XL went from 4 orders using a pack to **385**, and
4XL from 0 to **316**, worth $6.54 and $4.80 per order.
They still trail XS–2XL because Leafigure and CHRLEISURE stop at XX-Large, so every pack used there
ships a band small — which the optimiser only accepts when no true-size option exists.

**1,197 orders ship at least one substituted garment**, all of them at 3XL or 4XL, and all bought
automatically — substitution is a committed policy, not a review queue.

## Operational shape

| | |
|---|---|
| Single-brand baskets | 2,026 of 4,872 (42%) |
| Orders touching an AutoDS ON HOLD ASIN | **0** — those sizes are now routed around |
| Orders with a size substitution | 1,197 (all auto-bought) |
| Line items per basket | 1 (113) · 2 (639) · 3 (1,544) · 4 (1,423) · 5 (834) · 6 (319) |

The optimiser breaks cost ties toward **fewer line items, then fewer brands**, so it already prefers
a single-brand basket where one costs the same.

### Mixing policy: CHEAPEST (owner decision, 2026-11-17)

Mixing is **allowed**, across brands and across fabric families. The alternatives were priced
like-for-like on the same orders:

| Rule | Avg extra cost | Worst case | Orders unaffected |
|---|---:|---:|---:|
| **Cheapest — chosen** | **$0.00** | — | 100% |
| Same fabric family only | $0.55 | $14.98 | 93% |
| One brand only | $3.08 | $23.96 | 58% |

The four suppliers are two fabric families by stated composition: **Walifrey singles and Leafigure
2-packs are both 92% polyester / 8% elastane**, while **CHRLEISURE 4-packs and LZYVOO 6-packs are
both 78% polyester / 22% spandex**. Most mixing (1,716 of 2,057 mixed baskets) is Leafigure with
Walifrey — two brands, one stated blend.

Because cheapest is in force, the book does not block anything. It **labels** instead: `Fabrics`
lists the blends in a basket and `FabricMix` is `YES` when a parcel would contain both. **341 of
4,872 orders (7%) are flagged.** Those are the parcels where a customer could receive two different
fabrics, so they are the ones to watch if returns or "these don't match" complaints start appearing.

Switching policy later is a filter on `available_blocks()`, not a redesign.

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

The output flags three things that need a human eye: `SIZE SUBSTITUTED` with the supplier size each
item actually ships at, `FABRIC MIX` when a parcel would contain both blends, and `ON HOLD` when a
basket contains one of the three ASINs AutoDS is currently holding (`B0FVSL6RXW`, `B0FVSNPY34`,
`B0FVSL7S5H`).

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
  brands, fabrics, line items, and the `FabricMix`, `SizeSubstituted` and `OnHoldASINs` flags.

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
