# Amazon legging supplier search for B2G1F / B3G2F at 85% margin — 12 October 2026

> **CORRECTED 2026-10-12.** The market-depth findings below are WRONG. The query used
> Keepa's `outOfStockPercentage90_lte`, which filters on the **AMAZON** offer rather than
> the NEW offer; since Amazon itself stocks almost none of these listings, the filter
> silently emptied the result set (16,300 matches -> 1). Actual counts of durable women's
> single leggings: **20** under $4.50, **88** under $5.00, **223** under $5.99, **1,139**
> under $7.49 — not zero. Packs under $26.97: **3,098**, not 8. See
> [TUMMY-CONTROL-SUPPLIERS.md](TUMMY-CONTROL-SUPPLIERS.md) for the corrected data.
>
> **What still stands:** the margin arithmetic (85% needs <= $5.00/unit on B2G1F and
> <= $4.4955 on B3G2F, because the offer ships 3 and 5 units while billing 2 and 3), the
> kidswear trap, and the operational objection to Amazon multipacks. **What does not
> stand:** "no supplier can reach 85%" was asserted on an empty result set and has not
> been retested against the corrected query.

Live Keepa data, 90-day durable prices, in-stock listings only. ~900 API tokens spent.

## Verdict

**No Amazon supplier can deliver 85% margin on these offers, and none comes close to the
optionality requirement.** The best women's legging per-unit price found anywhere on
Amazon at a durable price is **$5.50**, available in **one colour and one size**. The
requirement is 10+ colours across XS–XL with *every* variant clearing **$4.50**.

Separately: **the Alibaba supplier already in place beats every Amazon option** on price
and on optionality. More on that below.

## The arithmetic that decides it

A Buy-N-Get-M-Free offer bills for the paid units but **ships all of them**, so the cost
base is the shipped count, not the paid count.

| Offer | Revenue | Units shipped | COGS budget at 85% | Per unit |
|---|---:|---:|---:|---:|
| Buy 2 Get 1 Free | $99.90 | 3 | $14.99 | **$5.00** |
| Buy 3 Get 2 Free | $149.85 | 5 | $22.48 | **$4.50** |

B3G2F is always the binding constraint, so a SKU eligible for both must clear **$4.4955
per unit landed**. Confirmed against Shopify: the pack product carries 270 variants
(27 colours x 2 lengths x XS–XL) at $49.95, so $99.90 and $149.85 are correct.

If the 85% is meant to be *after* card fees, the budget falls to **$3.93 / $3.57**. With a
5% returns reserve it falls to **$2.26 / $2.07**. Those are not reachable at any volume.

## What the market actually holds

Three independent checks, all agreeing.

**1. Market depth by price band** (counts of durable, in-stock women's legging listings):

| Margin target | Needs $/unit | Women's singles | Women's packs <= 6x ceiling |
|---|---:|---:|---:|
| 85% | $4.50 | **0** | 8 |
| 80% | $5.99 | **0** | — |
| 75% | $7.49 | **0** | — |
| 70% | $8.99 | **0** | — |
| 65% | $10.49 | 3 | — |

The three singles under $10.49 are *"Touched by Nature Girls' and Women Organic Cotton
Leggings, 0-3 Months"* — **baby clothes**. There are **zero** genuine women's single
leggings at a durable price under $10.49.

**2. All 8 qualifying women's pack listings**, every one above the ceiling:

| Brand | Pack | 90-day avg | Per unit | Size |
|---|---:|---:|---:|---|
| MIRITY | 4 | $24.85 | **$6.21** | S |
| MIRITY (2nd variant) | 4 | $21.99 | **$5.50** | S |
| No Nonsense | 2 | $18.20 | $9.10 | XL |
| No Nonsense | 2 | $21.62 | $10.81 | S |
| No Nonsense | 2 | $24.41 | $12.21 | M |
| No Nonsense | 2 | $24.44 | $12.22 | — |
| No Nonsense | 2 | $25.14 | $12.57 | 2X |
| No Nonsense | 2 | $26.80 | $13.40 | XL |

**3. Completeness sweep.** The 200 cheapest women's clothing multipacks on Amazon contain
exactly **one** legging listing, at **$17.67 per unit**. None at or under the ceiling.

## The one real candidate, and why it fails

**MIRITY 4-Pack Yoga Leggings** (parent `B0BLNQ6QFC`) is the only supplier whose per-unit
price approaches the target. Its full variant set:

- **12 variations listed, only 4 carry any price at all** — the other 8 have no offer.
- **3 distinct colours** ("Color 1", "Color 7", "Color 9") against a 10+ requirement.
- Priced sizes cover **S, L, XL only — no XS, no M.**
- Best unit **$5.50**, worst priced unit **$11.76**.

Because every variant must clear the margin, the worst-case price governs:

| Variant set | Per unit | B2G1F margin | B3G2F margin |
|---|---:|---:|---:|
| MIRITY best single variant | $5.50 | 83.49% | 81.66% |
| MIRITY worst priced variant | $11.76 | 64.68% | **60.75%** |
| No Nonsense cheapest | $9.10 | 72.67% | 69.64% |

So even the best Amazon supplier lands at **60.75%** across a usable variant set, not 85%.

## The finding that matters more

The supplier already in place is **better than every Amazon option**:

| Source | Per unit | B2G1F | B3G2F | Colours | Sizes |
|---|---:|---:|---:|---:|---|
| **Yiwu/Alibaba (current, FOB)** | **$6.99** | **79.01%** | **76.68%** | 27 live | XS–XL |
| MIRITY best variant | $5.50 | 83.49% | 81.66% | 1 | S only |
| MIRITY usable set | $11.76 | 64.68% | 60.75% | 3 | S, L, XL |
| No Nonsense | $9.10–13.40 | 62–73% | 58–70% | ~4 | partial |

At a flat $6.99 with no volume break, the existing supplier gives **79.0% / 76.7%** across
the **full 270-variant range**. No Amazon supplier offers both a better price and more than
three colours. Amazon sourcing is strictly worse here.

Caveat kept honest: $6.99 is the FOB quote. At the amortised landed costs recorded in the
weekly P&L ($14.02–18.36/unit including freight and duty) the same offers yield **53–58%**,
which is the real comparison if Amazon prices are treated as landed. Amazon's prices
include delivery to the customer; the Alibaba figure does not. Both framings are shown
because the honest answer depends on which one is used, and the landed figure is the one
that has actually been measured.

## What would reach 85%

Only two levers, since supply does not exist at $4.50:

| At this unit cost | B2G1F needs | B3G2F needs |
|---|---|---|
| $4.50 | $89.91 (have $99.90 — clears) | $149.85 (exactly clears) |
| $5.50 | $109.95 → $54.98/legging | $183.25 → $61.08/legging |
| $6.99 | $139.80 → $69.90/legging | $233.00 → $77.67/legging |

So at the current $6.99 supply, an 85% B3G2F requires the bundle to retail at **$233**
instead of $149.85 — a $77.67 per-legging list price. That is a repositioning decision,
not a sourcing one.

**Recommendation:** keep B2G1F and B3G2F on the existing supplier at 79% / 77%, and treat
85% as reachable only by raising bundle price or cutting the free-unit count. Do not switch
legging supply to Amazon: it costs more per unit across any usable range and collapses
colour choice from 27 to 3.

## Operational blocker, independent of margin

Even if a qualifying pack existed, Amazon multipacks do not fulfil these offers cleanly. A
4-pack arrives as **one carton of four leggings, in one size, in the pack's fixed colour
assortment**. A B2G1F customer ordering three different colours in size M cannot be served
from it; a B3G2F customer needs five. That turns a dropship order into held inventory with
a leftover unit, which is a different business from the AutoDS flow now in place. The
single-unit listings that *would* dropship cleanly are the ones that do not exist under
$10.49.

## Method and reproducibility

Pipeline in [`keepa/`](keepa/). `python analyze.py survey` reproduces the depth table;
`python analyze.py hunt` reproduces the brand roll-up. Both take `--dry-run`.

Two errors were caught and corrected during this run, both worth recording:

1. **A first pass reported "Amazon Essentials: 81 variants, 37 colours, XS–XL, 85.1%
   margin" — it was entirely children's clothing.** A `rootCategory=Clothing` sweep for
   "leggings pack" returns girls' character leggings (Star Wars, Wonder Woman, Harry
   Potter) whose S/M/L labels are kids' sizes. They dominate the cheap end of the band.
   Any Amazon price sweep for cheap leggings must exclude kidswear or it will produce a
   false positive of exactly this shape.
2. Keepa's documented `✜` title-exclusion marker **silently returns zero matches** rather
   than excluding (baseline 42,300 → 0), and the `categories_include` nodes from its
   category search return zero even at a $100 cap. Kid-term filtering is therefore done
   in Python, not in the query.

All prices are 90-day time-weighted averages of the NEW offer, so clearance spikes are
excluded by construction. Read-only: no Shopify, cart, order, theme or AutoDS state was
touched, and no storefront request was made.
