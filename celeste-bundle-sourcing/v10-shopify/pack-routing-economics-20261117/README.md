# Pack vs singles — what cheapest-basket fulfilment is worth

Prepared November 17, 2026. Analysis only; nothing was changed in AutoDS, Shopify or at any supplier.

**Question:** when a customer builds a custom bundle, can it be filled more cheaply by buying a
supplier *pack* instead of individual pairs?

**Answer: yes, in 93% of cases, worth $1.73–$9.50 per order on average and up to $23.96.** At the
6-pair tier it takes COGS from **35.8% to 29.9% of revenue** — roughly six points of margin. But
AutoDS cannot express it (see *The catch*).

## The three ASINs you linked

| Link | What it is | Verdict |
|---|---|---|
| `B0D6B1RTF4` | Leafigure 2-pack, **2 × Black**, Small-Medium | Usable |
| `B0H98PL5LQ` | CHRLEISURE 4-pack, **Black/Grey/Navy/Wine**, $19.99 | Usable — the cheapest 4-pack |
| `B0DHG8KP5L` | LZYVOO 6-pack, **Black,black,navy,brown,army Green,cassis**, X-Large | **Not usable** |

`B0DHG8KP5L` is the **cassis** mix again — the same child that has come up twice before and that
broke the November 16 import. Cassis is not a Celeste colour, so no store combination maps to it.
The All Colours 6-pack is **`B0DHGBBJSZ`** at X-Large.

## The Leafigure 2-pack is the real unlock

The November 10 work recorded only four 2-pack mixes. The live family actually has **16 colour
options × 3 sizes**, of which **10 are expressible in Celeste's palette** — including a solid
2-pack of *every* colour except Evening Red:

| Leafigure option | Celeste | Small-Medium | Large-X-Large | XX-Large |
|---|---|---|---|---|
| Black | 2 × Black | `B0D6B1RTF4` | `B0D6B1PGNH` | `B0D69X35QQ` |
| Grey | 2 × Volcanic Ash | `B0GYX6BKYC` | `B0GYWV17Y1` | `B0GYYJQ5KC` |
| Navy Blue | 2 × Carbon | `B0GYX2NGRC` | `B0GYX3BZXT` | `B0GYX635G9` |
| Brown | 2 × Hot Fudge | `B0GYX2KG16` | `B0GYYLJ8C6` | `B0GYX8RC76` |
| Army Green | 2 × Grass Grey Green | `B0GYYRTSTB` | `B0GYYFBN1L` | `B0GYX2KSLB` |
| Black/Grey | Black + Volcanic Ash | `B0DG28932G` | `B0DG24M3VB` | `B0DG2DSY4Z` |
| Black/Navy Blue | Black + Carbon | `B0DG27B6M6` | `B0DG28C7C2` | `B0DG2NGFBJ` |
| Black/Brown | Black + Hot Fudge | `B0DG22GYB6` | `B0DG29X95G` | `B0DG22WRXG` |
| Black/Army Green | Black + Grass Grey Green | `B0F1CN2GWF` | `B0F1CQM3Z4` | `B0F1CNYQW6` |
| Black/Red | Black + Evening Red | `B0GYWPTSC7` | `B0GYWXSGB4` | `B0GYWZT7N6` |

Black is $12.99 / $13.99 / $14.99; every other option is $14.99. Because a 2-pack of any single
colour exists, almost any even-count combination can be assembled from 2-packs — which is why
coverage is 93% rather than the handful of exact pack matches found earlier.

## What it saves

Cheapest exact-cover basket vs buying all singles, across every colour set at every tier:

| Tier | Pairs | Colour sets | Cheaper via packs | Avg saving | Best case |
|---|---:|---:|---:|---:|---:|
| B1G1F | 2 | 21 | 10 (48%) | $1.73 | $4.99 |
| B2G2F | 4 | 126 | 110 (87%) | $5.22 | $18.97 |
| B3G3F | 6 | 462 | 446 (97%) | $9.50 | $23.96 |

Across all 1,827 size × colour-set combinations, **1,698 (93%) are cheaper with a pack**. Median
saving $7.98.

**Margin at the 6-pair tier ($159.95):** all-singles COGS averages 35.8%; cheapest-basket averages
**29.9%**.

Biggest single win: 6 pairs at 2XL, `Black + 2 × Hot Fudge + Volcanic Ash + Carbon + Evening Red`
→ one Leafigure `2x Hot Fudge` + one CHRLEISURE `BK+VA+CB+ER` = **$23.96 saved**.

## Operational shape

| | |
|---|---|
| Supplier line items per order | 1 (51 cases), 2 (294), 3 (696), 4 (516), 5 (222), 6 (48) |
| Single-brand routes | 799 of 1,827 (44%) |
| Two-brand routes | 1,028 (56%) |

Restricting to single-brand baskets does **not** cost much — single-brand routes average a *higher*
saving ($10.33 vs $9.50 at six pairs), because solid 2-packs and the 6-packs are efficient on their
own. If mixed fabric in one parcel is a concern, a single-brand-only rule is close to free.

## Sizes

Pack routing works at **XS–2XL only**:

- Leafigure 2-packs: Small-Medium, Large-X-Large, XX-Large
- CHRLEISURE 4-packs: Small, Medium, Large, X-Large, XX-Large
- LZYVOO 6-packs: adds 3X-Large
- Above 2XL only LZYVOO 6-packs exist, and nothing at 4XL

So 3XL and 4XL stay on Walifrey singles, exactly as connected today.

## The catch — AutoDS cannot do this

AutoDS maps **one Shopify variant to one supplier Buy ID**. It has no order-level view, so it cannot
look at a whole 6-pair bundle and decide to buy one 4-pack plus one 2-pack. The mapping connected on
November 17 therefore buys **singles, always** — correct and working, just not the cheapest basket.

Three ways to capture the saving:

1. **Fixed-pack products.** The three Shopify drafts — *V10 - 2 / 4 / 6 Pair Fixed Pack*, 12 / 20 /
   24 variants — are exactly this: the customer picks a preset, which is one pack SKU at the pack
   price. Cheapest and simplest, but it removes free colour choice. They are still DRAFT and
   `0 in stock`.
2. **An order-side basket optimiser.** Keep free colour choice, and run each order through the
   optimiser in `PACK-VS-SINGLES.csv` to get the cheapest purchase list. This needs purchasing
   outside AutoDS's auto-order, or a middleware step before it.
3. **Do nothing.** Accept singles cost on custom bundles. Margin is still 64% at the six-pair tier.

Option 1 and 2 are not exclusive: presets could route to packs while custom bundles fall back to
singles.

## Files

- `PACK-VS-SINGLES.csv` — 1,827 rows: tier × size band × colour set, with the cheapest route, its
  supplier items, pack cost, singles cost, saving and saving %.
- `build_pack_economics.py` — generator. Prices are the recorded observations (Walifrey from
  AutoDS's live read 2026-11-17; Leafigure, CHRLEISURE and LZYVOO from the November 10–11 capture),
  not fresh checkout quotes.

## Caveats

- **Two brands in one parcel means different fabric, shade and fit.** `../pack-routing-20261110/research/four-six.md` warns about this; the single-brand column lets you avoid it cheaply.
- **Pack prices are a week old** and were never verified at checkout. Delivery is unquoted, and a multi-item basket may not ship as one parcel.
- **Leafigure is "Regular" / ankle length**, with a 26–26.5 inch inseam per its chart. Capri children exist in the same family and must never be substituted.
- Nothing here revisits the `NOT_APPROVED` commercial status of these supplier families.
