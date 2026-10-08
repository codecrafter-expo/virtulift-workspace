# Break-even: what the leggings would have to cost, and what they do cost

_Generated from `data/pnl.json` (engine run `2026-08-30T11:44:12`) and `config/cogs.json` by `build/breakeven.py`. Regenerate with `python build/breakeven.py` after any engine run._

> **COGS is RESOLVED.** The supplier ladder is quoted at 1, 2 and 5 units and prices 59 of the 59 legging units in the window. This file previously asked "what would landed cost have to be?" into a vacuum. It can now put the real number next to the answer.

## The answer, in four lines

| | per legging unit |
|---|---:|
| The week **breaks even** at | **$9.63** |
| The leggings **actually cost** (blended over 59 units) | **$16.86** |
| Gap | **$7.23 too expensive, 75.1% over** |
| Even at the **cheapest rate the supplier has quoted** ($14.02, the 5-unit tier) the week still loses | **$258.81** |

That is against **full Meta spend** - the money that actually left the bank - and processing fees USED of $57.08 (actual + modeled estimate, F-01). Both figures are still ceilings: outbound shipping on all 45 orders and 8 unsourced physical units are held at $0.

## Method

```
pool   = net product revenue + shipping charged - processing fee - marketing cost
BE(m)  = (pool - m x total net revenue) / legging units in the order
```

`BE(0)` is the landed cost at which net profit is exactly $0. `BE@5%` and `BE@25%` are the landed costs at which the order stops clearing the SPEC 5 *Thin* and *Profitable* thresholds. `actual` is the landed cost the ladder assigns that order (tier chosen by the order's legging count). `gap` = `BE(0) - actual`: negative means the order loses that much per unit.

**Every BE figure is an UPPER BOUND and every profit figure a CEILING.** Each remaining TBD is held at its most favourable value: outbound shipping $0, unsourced non-legging COGS $0, and an unsettled processing fee at the part already known. The true break-even is at or below the number shown; the true loss is larger. Never the other way round.

`BE-alt` re-runs `BE(0)` with campaign spend divided by **matched Shopify orders** instead of Meta's purchase count - an equally defensible allocation (SPEC 2.2, workbook assumption A-04), and the harsher one, because one of the Meta purchases it divides by is a known CAPI phantom.

## A. The supplier ladder

Source: Alibaba checkout screenshots supplied by the operator at three quantities (1, 2, 5). The product page itself could not be machine-read: it served a slider CAPTCHA to both the sandboxed browser and the operator's authenticated Chrome profile on 2026-08-30, and no Firecrawl or Bright Data MCP is connected. No supplier price was estimated, recalled, or inferred from comparable listings.

| units | goods | inbound shipping | import | sales tax | pay fee | credit | total paid | **landed / unit** (default basis) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6.99 | 7.37 | 3.49 | 1.12 | 0.51 | -2.00 | 17.48 | **18.36** |
| 2 | 13.98 | 9.87 | 6.96 | 2.20 | 0.93 | -2.00 | 31.94 | **15.87** |
| 5 | 34.95 | 15.63 | 17.38 | 5.49 | 2.14 | -2.00 | 73.59 | **14.02** |

Default basis = **goods + inbound shipping + import + payment fee**, over units. Sales tax is excluded (the checkout offers a resale exemption, so it is recoverable and not a true cost of goods); the -$2.00 credit is excluded (a one-off promotion, identical at all three tiers, that will not repeat at volume). Section D prices every alternative.

**The unit price is flat at $6.99 at all three tiers.** There is no volume price break. 100% of the tier effect ($18.36 -> $14.02, a 23.6% drop) is amortised freight, duty and payment fee. Freight and duty are $11.37 of the $18.36 1-unit landed cost - **more than the garment itself**.

This week's 59 legging units land as: 1u @ $18.36 + 2u @ $15.87 + 5u @ $14.02  (units: 31 at the 1-unit tier, 18 at the 2-unit tier, 10 at the 5-unit tier) = **$995.02**.

> **Caveat, unresolved and material.** APPLIED AS INSTRUCTED, BUT SEE THIS. The three quotes ship to the operator's own Chicago address with a Sep 08-17 delivery window - that is a stock purchase to self, not a per-customer dropship, and it lands 9-18 days AFTER the orders in this window. If inventory is in fact bought in bulk and picked from, the correct COGS is ONE blended landed cost for the whole buy, not a per-order tier. Separately, 6 orders in the window carry 'AliExpress Order #' note attributes - AliExpress is the retail dropship arm, a DIFFERENT channel from this Alibaba B2B quote, so part of the week may not be sourced at these prices at all. Both alternatives are quantified in BREAKEVEN.md; the per-order tiering below is what the brief specified.

## B. Per order

| order | channel | leg units | other phys | net rev | fee | mktg | pool | BE(0) | actual | gap | ceiling | BE@5% | BE@25% | BE-alt |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| #1075 | Paid | 1 | 0 | 44.85 | 1.60 | 55.52 | -12.27 | -12.27 | 18.36 | -30.63 | -30.63 | -14.51 | -23.48 | -19.21 |
| #1055 | Paid | 2 | 0 | 39.95 | 1.70 | 55.52 | -17.27 | -8.64 | 15.87 | -24.51 | -49.01 | -9.63 | -13.63 | -12.11 |
| #1040 | Paid | 2 | 0 | 44.85 | 2.06 | 55.52 | -12.73 | -6.37 | 15.87 | -22.24 | -44.47 | -7.49 | -11.97 | -9.84 |
| #1041 | Paid | 2 | 0 | 48.35 | 1.99 | 55.52 | -9.16 | -4.58 | 15.87 | -20.45 | -40.90 | -5.79 | -10.62 | -8.05 |
| #1054 | Paid | 2 | 0 | 49.14 | 1.73~ | 55.52 | -8.11 | -4.06 | 15.87 | -19.93 | -39.85 | -5.28 | -10.20 | -7.53 |
| #1042 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1043 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1044 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1045 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1046 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1047 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1048 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1064 | Seeding/Gifted | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 18.36 | -18.36 | -18.36 | 0.00 | 0.00 | 0.00 |
| #1078 | Paid | 1 | 1 | 61.81 | 2.14 | 55.52 | 4.15 | 4.15 | 18.36 | -14.21 | -14.21+ | 1.06 | -11.30 | -2.79 |
| #1039 | Paid | 2 | 0 | 68.33 | 2.87 | 55.52 | 9.94 | 4.97 | 15.87 | -10.90 | -21.80 | 3.26 | -3.57 | 1.50 |
| #1074 | Paid | 5 | 0 | 84.39 | 3.25 | 55.52 | 25.62 | 5.12 | 14.02 | -8.90 | -44.48 | 4.28 | 0.90 | 3.74 |
| #1082 | Paid | 2 | 0 | 49.43 | 2.22 | 27.04 | 20.17 | 10.09 | 15.87 | -5.78 | -11.57 | 8.85 | 3.91 | 10.09 |
| #1073 | Paid | 2 | 0 | 49.34 | 1.73 | 27.04 | 20.57 | 10.29 | 15.87 | -5.58 | -11.17 | 9.05 | 4.12 | 10.29 |
| #1076 | Paid | 2 | 0 | 49.34 | 1.73 | 27.04 | 20.57 | 10.29 | 15.87 | -5.58 | -11.17 | 9.05 | 4.12 | 10.29 |
| #1079 | Paid | 5 | 0 | 84.39 | 2.41~ | 27.04 | 54.94 | 10.99 | 14.02 | -3.03 | -15.16 | 10.14 | 6.77 | 10.99 |
| #1057 | Organic | 1 | 0 | 14.90 | 1.01 | 0.00 | 13.89 | 13.89 | 18.36 | -4.47 | -4.47 | 13.15 | 10.17 | 13.89 |
| #1056 | Organic | 1 | 0 | 14.90 | 0.73 | 0.00 | 14.17 | 14.17 | 18.36 | -4.19 | -4.19 | 13.43 | 10.45 | 14.17 |
| #1058 | Organic | 1 | 0 | 14.90 | 0.73 | 0.00 | 14.17 | 14.17 | 18.36 | -4.19 | -4.19 | 13.43 | 10.45 | 14.17 |
| #1059 | Organic | 1 | 0 | 14.90 | 0.73 | 0.00 | 14.17 | 14.17 | 18.36 | -4.19 | -4.19 | 13.43 | 10.45 | 14.17 |
| #1061 | Organic | 1 | 0 | 14.90 | 0.73 | 0.00 | 14.17 | 14.17 | 18.36 | -4.19 | -4.19 | 13.43 | 10.45 | 14.17 |
| #1052 | Organic | 1 | 0 | 16.94 | 1.08 | 0.00 | 15.86 | 15.86 | 18.36 | -2.50 | -2.50 | 15.01 | 11.63 | 15.86 |
| #1063 | Paid | 1 | 0 | 44.85 | 1.60 | 27.04 | 16.21 | 16.21 | 18.36 | -2.15 | -2.15 | 13.97 | 5.00 | 16.21 |
| #1049 | Organic | 1 | 0 | 18.40 | 0.83 | 0.00 | 17.57 | 17.57 | 18.36 | -0.79 | -0.79 | 16.65 | 12.97 | 17.57 |
| #1051 | Organic | 1 | 0 | 18.89 | 1.15 | 0.00 | 17.74 | 17.74 | 18.36 | -0.62 | -0.62 | 16.80 | 13.02 | 17.74 |
| #1050 | Organic | 1 | 0 | 18.89 | 0.85 | 0.00 | 18.04 | 18.04 | 18.36 | -0.32 | -0.32 | 17.10 | 13.32 | 18.04 |
| #1067 | Organic | 1 | 0 | 19.39 | 1.17 | 0.00 | 18.22 | 18.22 | 18.36 | -0.14 | -0.14 | 17.25 | 13.37 | 18.22 |
| #1053 | Organic | 1 | 0 | 19.19 | 0.86 | 0.00 | 18.33 | 18.33 | 18.36 | -0.03 | -0.03 | 17.37 | 13.53 | 18.33 |
| #1060 | Organic | 1 | 0 | 19.19 | 0.86 | 0.00 | 18.33 | 18.33 | 18.36 | -0.03 | -0.03 | 17.37 | 13.53 | 18.33 |
| #1065 | Organic | 1 | 0 | 19.19 | 0.86 | 0.00 | 18.33 | 18.33 | 18.36 | -0.03 | -0.03 | 17.37 | 13.53 | 18.33 |
| #1066 | Organic | 1 | 0 | 19.19 | 0.86 | 0.00 | 18.33 | 18.33 | 18.36 | -0.03 | -0.03 | 17.37 | 13.53 | 18.33 |
| #1068 | Organic | 1 | 0 | 19.39 | 0.86 | 0.00 | 18.53 | 18.53 | 18.36 | +0.17 | +0.17 | 17.56 | 13.68 | 18.53 |
| #1069 | Organic | 1 | 0 | 19.39 | 0.86 | 0.00 | 18.53 | 18.53 | 18.36 | +0.17 | +0.17 | 17.56 | 13.68 | 18.53 |
| #1071 | Organic | 1 | 0 | 19.39 | 0.86 | 0.00 | 18.53 | 18.53 | 18.36 | +0.17 | +0.17 | 17.56 | 13.68 | 18.53 |
| #1080 | Organic | 1 | 0 | 19.48 | 0.79 | 0.00 | 18.69 | 18.69 | 18.36 | +0.33 | +0.33 | 17.72 | 13.82 | 18.69 |
| #1081 | Organic | 1 | 0 | 19.48 | 0.79 | 0.00 | 18.69 | 18.69 | 18.36 | +0.33 | +0.33 | 17.72 | 13.82 | 18.69 |
| #1083 | Paid | 2 | 0 | 69.41 | 2.04 | 27.04 | 40.33 | 20.17 | 15.87 | +4.30 | +8.59 | 18.43 | 11.49 | 20.17 |
| #1077 | Organic | 1 | 1 | 39.34 | 1.44 | 0.00 | 37.90 | 37.90 | 18.36 | +19.54 | +19.54+ | 35.93 | 28.07 | 37.90 |
| #1062 | Unattributed | 0 | 2 | 78.31 | 6.25~ | TBD | n/a | n/a | n/a | n/a | n/a+ | n/a | n/a | n/a |
| #1070 | Unattributed | 0 | 2 | 44.80 | 1.99~ | TBD | n/a | n/a | n/a | n/a | n/a+ | n/a | n/a | n/a |
| #1072 | Unattributed | 0 | 2 | 34.83 | 1.72~ | TBD | n/a | n/a | n/a | n/a | n/a+ | n/a | n/a | n/a |

`~` = the fee shown contains a MODELED component (ESTIMATE, F-01): at least one captured tender leg on that order carries no Shopify fee record and is priced at the standard-family era rate off the operator rate card. `*` = a pre-fee-pass floor (should not appear on a current build). `+` on a ceiling = the order also contains an unsourced physical unit costed at $0, so its real result is worse still. `n/a` in a BE column means the order contains zero legging units, so the supplier ladder cannot resolve it at all.

**Subtotals.** Paid: 14 orders, 31 legging units, pool $152.96 -> BE(0) **$4.93/unit**, profit ceiling **-$327.98**.  Organic: 20 orders, 20 legging units, pool $362.19 -> BE(0) **$18.11/unit**, profit ceiling **-$5.01**.

Read the Organic line carefully: it is the *only* positive block in the week, and it is positive **only because marketing is booked at a hard $0.00 by rule** while $94.76 of real spend sits unallocated.

## C. The week, plainly

59 legging units. Total net revenue $1326.61. Processing fees USED $57.08 = $51.25 actual + $5.83 MODELED estimate on the 5 orders with a record-less leg (F-01; the standard-family model is the LOW side, so the real figure can only be higher).

| Marketing treatment | charged | BE(0) / unit | actual $16.86 | at 5% | at 25% | week result |
|---|---:|---:|---:|---:|---:|---:|
| Assigned per-result only | $606.40 | **$11.24** | -5.62 | $10.12 | $5.62 | **-$331.89** |
| Spend / matched Shopify orders (SPEC 2.2 alt) | $661.92 | **$10.30** | -6.56 | $9.17 | $4.68 | **-$387.41** |
| FULL Meta spend - the money actually leaving the bank | $701.16 | **$9.63** | -7.23 | $8.51 | $4.01 | **-$426.65** |
| No marketing at all | $0.00 | **$21.52** | +4.66 | $20.39 | $15.90 | **$274.51** |

**Statement: the week breaks even at a landed cost of $9.63 per legging unit, and the leggings cost $16.86.** ($1326.61 net revenue - $57.08 processing fees - $701.16 Meta spend = $568.37, over 59 legging units.)

The **$11.24** row is the flattering one: it charges the week only the $606.40 that per-result attribution assigns and quietly forgets the $94.76 that was still spent.

To clear the SPEC 5 *Profitable* threshold of 25% net margin against full spend, landed cost would have to be **$4.01 per unit** - **below the $6.99 the garment itself costs**, before a cent of freight or duty. That threshold is not reachable by sourcing at any quantity.

## D. Sensitivity - every landed-cost basis

Per-order tiering is retained inside every row; only the basis changes. Fees held at the $57.08 floor. Outbound shipping and the 8 unsourced units still excluded, so every cell is a ceiling.

| basis | 1u | 2u | 5u | week legging COGS | vs default | @ attributed $606.40 | @ full spend $701.16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| goods + inbound shipping only | 14.36 | 11.93 | 10.12 | 761.10 | -233.92 | -$97.97 | -$192.73 |
| goods + shipping + import duty | 17.85 | 15.41 | 13.59 | 966.63 | -28.39 | -$303.50 | -$398.26 |
| **DEFAULT** goods + shipping + import + payment fee | 18.36 | 15.87 | 14.02 | 995.02 | +0.00 | -$331.89 | -$426.65 |
| + sales tax (resale exemption NOT filed) | 19.48 | 16.97 | 15.12 | 1060.54 | +65.52 | -$397.41 | -$492.17 |
| total paid incl. the -$2.00 promo credit | 17.48 | 15.97 | 14.72 | 976.54 | -18.48 | -$313.41 | -$408.17 |

And the same week under a **single flat rate** for all 59 units, using only rates the supplier has actually quoted - no rate is extrapolated to a 59-unit buy:

| flat rate | week legging COGS | @ attributed | @ full spend |
|---|---:|---:|---:|
| all 59 units @ $18.36 (the 1-unit tier) | 1083.24 | -$420.11 | -$514.87 |
| all 59 units @ $15.87 (the 2-unit tier) | 936.33 | -$273.20 | -$367.96 |
| all 59 units @ $14.02 (the 5-unit tier) | 827.18 | -$164.05 | -$258.81 |
| **per-order tiering (what is applied)** | **995.02** | **-$331.89** | **-$426.65** |

**Every cell in both tables is negative.** The most favourable construction in the entire matrix - cheapest basis, attributed-only marketing, no outbound shipping, 8 units free - is -$97.97, and that basis is indefensible: it drops $3.49/unit of import duty on a $6.99 garment.

## E. What has to change, and by how much

The week is short **$426.65** against full Meta spend. Below, each lever is moved **alone**, everything else held at this week's actuals, to close exactly that gap. They are not additive and each assumes no behavioural response - a real fix mixes them and the elasticities will bite.

| lever | today | must become | move |
|---|---:|---:|---|
| **Landed cost** / legging unit | $16.86 | $9.63 | **-42.9%** |
| **Marketing** (total spend) | $701.16 | $274.51 | **-60.8%** |
| **CAC** per revenue order | $18.95 | $7.42 | **-60.8%** |
| **Discounting** (product discount rate) | 50.9% of gross | 32.6% | **give back $426.65 of the $1186.26 discounted** |
| **Net revenue** (price or AOV, same units) | $1326.61 | $1753.26 | **+32.2%** |
| **AOV** on revenue orders | $35.85 | $47.38 | **+$11.53/order** |

### Which of these is actually available

- **Cost: mostly closed.** The supplier quotes a flat $6.99 garment at every tier, so there is no volume discount left to win on the goods - only on freight and duty, which are $9.87 of the $16.86 blended landed cost. Break-even at $9.63 leaves only **$2.64 per unit for freight, duty and the payment fee** once the $6.99 garment is paid for - against $7.03 per unit at the cheapest tier the supplier has ever quoted. Collapsing the entire week onto that best quoted rate ($14.02) still leaves $258.81 of loss.
- **Discounting: the largest single lever, and it is self-inflicted.** The week discounted **$1186.26 off $2331.28 of gross product revenue - 50.9%**. Closing the gap needs $426.65 of that back, i.e. cutting the discount rate to 32.6%. Nothing about the supplier changes; this is a pricing decision.
- **Marketing: structurally broken at this AOV.** $701.16 bought 14 paid orders. Blended CAC is $18.95 per revenue order. Contribution per revenue order before marketing - after fees and after the goods - is **$11.39**. You earn $11.39 per paying order and pay $18.95 to acquire one. **Scale makes this worse, not better.**
- **Price/AOV: plausible but large.** +32.2% of net revenue on the same unit count. Given the 50.9% discount rate, most of that is available simply by discounting less - the same lever as above, seen from the other side.
- **Seeding is a separate, decided cost.** 8 gifted orders carry $146.88 of real landed COGS against $0.00 of revenue. That is 34.4% of the gap on its own. It is a marketing investment, not a leak - but it must be budgeted as marketing, not buried in COGS.

**The honest summary: this product does not work at this price with paid acquisition attached.** Even the organic block - with marketing booked at a hard $0.00 by rule - carries a profit ceiling of only -$5.01 across 20 orders; every paid cohort is negative before outbound shipping is even priced. The two levers that matter are the 50.9% discount rate and the $18.95 CAC, and neither is a sourcing problem.

## F. Certainty register - what the data already entails

Net profit still renders as *Pending inputs* everywhere, because outbound shipping blocks all 45 orders. But a **ceiling** (every unknown held at $0) can disprove profitability even when it cannot establish it.

- **Cannot be profitable at any value of the missing inputs - 35 of 45 orders.** Their profit ceiling is already negative: -$509.17 in total.
- **Negative before a single dollar of goods - 5 order(s):** `#1075` ($-12.27/unit), `#1055` ($-8.64/unit), `#1040` ($-6.37/unit), `#1041` ($-4.58/unit), `#1054` ($-4.06/unit). Revenue minus fees minus assigned ad cost is already below zero.
- **8 gifted order(s)** (`#1042`, `#1043`, `#1044`, `#1045`, `#1046`, `#1047`, `#1048`, `#1064`): pool is exactly $0.00, so net profit = -COGS with certainty. 8 legging units, **$146.88** of pure cost.
- **Break-even undefined - 3 order(s):** `#1062`, `#1070`, `#1072`. Zero legging units, so the supplier ladder cannot resolve them at all; they are gated on `non_legging_cogs` plus a marketing TBD that nothing in this dataset resolves.

## G. What is still TBD, and what resolves it

| open input | blocks | resolved by |
|---|---|---|
| `outbound_shipping_cost_paid` + `outbound_shipping_cost_basis` | **all 45 orders** - the only reason no order has a real `net_profit` | the shipping bill / carrier invoice for the window. Set the basis first: a per-unit number entered under a `per_order` basis understates the two 5-unit orders 5x, and `#1062` shipped First Class Package International. |
| `non_legging_cogs` for Bikers / Pants / Sports Bras / Tank Tops | 8 units on 5 orders (`#1062`, `#1070`, `#1072`, `#1077`, `#1078`), carrying $259.09 of counted revenue | a supplier quote for those four product types. Filling the legging ladder does **not** unblock them. |
| 5 record-less processing-fee leg(s) | nothing any more - they carry a MODELED ESTIMATE totalling $5.83 (F-01), so fees no longer block any order | Shopify payouts, once settled: the actual record replaces the model automatically. |
| marketing cost on `#1062`, `#1070`, `#1072` | their net profit | not resolvable from this dataset - Shop-app orders carry no customer-journey data. |
| per-order vs blended sourcing (`tier_assignment_caveat`) | which column of section D is right | confirmation of whether inventory is bought per-order or in bulk and picked. Section D bounds the answer: $827.18 to $1083.24 of week COGS. |

**Shipping protection stays out of the ladder.** It is a Kaching cart upsell, not a physical good: its cost is a contingent claims liability (replacement shipments actually issued), not a per-unit landed cost. Its explicit $0.00 landed cost is a measured fact, not a default - realized claims in this window are $0.00 because refunds across all 45 orders total $0.00. The tail risk on orders placed this week remains open.
