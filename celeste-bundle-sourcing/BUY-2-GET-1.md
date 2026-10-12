# Buy 2, Get 1 Free — Amazon gym-apparel analysis

**Superseding qualification status:** the [size/color price screen](VARIANT-AUDIT.md) covers all 15 products and found eight with price spikes. Full child-offer and delivery qualification remains incomplete. **No product is approved for either offer under the full-variant $10 rule.** The examples below must not be treated as approved range costs or achieved margins.

Prepared 12 October 2026 using the Amazon candidate snapshot from the same day's [sourcing report](RESEARCH.md) and [15-row candidate table](candidates.csv). This is a new offer calculation, not a fresh supplier-price or stock check. All earlier size, color, quality, and shipping limitations remain.

**Cheapest three-category item subtotal: $12.45 + unquoted delivery. Practical leggings/bra/shorts benchmark: $23.97 + unquoted delivery. Neither is a verified matching-size outfit.** Use a **$30 delivered ceiling** only when all three exact garments actually meet your $10-per-item delivered cap.

**Conditional unrestricted sale-price schedule:** leggings **$79.95**, jacket **$74.95**, bra **$69.95**, shorts **$64.95**, tank **$59.95**. At $30 total landed cost and a 5% refunded-revenue reserve, the worst three-item bundle produces **69.98% before payment fees and any costs outside that $30**. It holds 65% only when the remaining costs total **$5.97 or less**. Actual payment rates are deliberately left as inputs.

For a lower-priced preset, leggings $69.95 + bra $59.95 + free shorts $29.95 collect **$129.90**. At $30 total cost, that yields **71.91% before payment and other unquoted costs**, leaving **$8.97** of headroom to a 65% target. This requires restricting the preset to those categories.

## What changes from Buy 3, Get 2

The five sourcing categories stay the same, but each qualifying bundle now contains **three garments**:

```
Revenue = sum of the TWO highest selling prices
Free item = the ONE lowest-priced garment
COGS = cost of ALL THREE garments
```

This analysis assumes unrestricted category repeats unless stated otherwise. Three tanks means paying for two tanks and supplying three. Inventory for repeated exact SKUs has not been verified; repeat-category baskets are used to stress-test the offer. The sourcing assumption remains one garment per SKU, with no multipack price division.

A three-item promotion does not make two items free in a five-item outfit. This report models exactly three qualifying items; behavior for larger baskets must follow the actual discount implementation.

The biggest operational change is delivery. The earlier Amazon listings advertised free standard delivery to ZIP 10461 on Amazon-shipped orders **over $35**. Three garments priced at no more than $10 each subtotal at most **$30**, so the three-piece basket cannot meet that threshold from these garments alone. **Free Amazon shipping is not established.** Prime membership or any alternative delivery entitlement was not confirmed.

If the customer receives three separate supplier orders, count all three shipping charges. If Amazon fulfills a single three-item order, count that order's delivery charge once. Do not buy unrequested filler to reach $35 or assign it zero cost. The proposed preset and unrestricted prices exceed the store's stated $75 free-shipping threshold, so the merchant absorbs any delivery charge. A free-shipping promise on your store does not remove Amazon's charge.

## Sourcing and three-item costs

No new suppliers are introduced: Amazon only, women's gym apparel, selected garment prices under $10, with XS–XL preferred. The earlier research contains three candidates in each of five categories. It does **not** establish an XS–XL under-cap range, nor exact same-size outfits.

### Lowest observed three distinct categories

| Garment | Observed selected variant | Item price |
|---|---|---:|
| [Amazon Essentials full-length pocket leggings](https://www.amazon.com/dp/B0F79VMLTK?th=1&psc=1) | Navy XS | $2.47 |
| [Amazon Essentials strappy sports bra](https://www.amazon.com/dp/B0F79VMRCJ?th=1&psc=1) | Black XS | $3.99 |
| [DLOODA gym biker shorts](https://www.amazon.com/dp/B0GGZ2WWB1?th=1&psc=1) | Black L | $5.99 |
| **Subtotal** | **Mixed sizes; selected clearance-like offers** | **$12.45** |

This is the lowest sum of three distinct category minima in the researched list, not proof of the lowest available product anywhere on Amazon. It excludes unquoted delivery/tax and cannot be sold as a verified same-size outfit. The $2.47 legging remains a narrow XS offer; changing its size previously changed the style and availability.

### More practical gym preset: leggings + bra + shorts

| Garment | Observed selected variant | Item price |
|---|---|---:|
| [Walifrey full-length pocket leggings](https://www.amazon.com/dp/B0CBS1RSBD?th=1&psc=1) | Black S–M | $7.99 |
| [Buauty medium-support sports bra](https://www.amazon.com/dp/B0D1FRQVBJ?th=1&psc=1) | Black L | $9.99 |
| [DLOODA pocket biker shorts](https://www.amazon.com/dp/B0GGZ2WWB1?th=1&psc=1) | Black L | $5.99 |
| **Subtotal** | **Planning benchmark, not matching-size verification** | **$23.97** |

These candidates have more usable price levels and an all-black starting palette, but coordinated fabric, fit, and color were not sample-tested. In particular, the bra was $14.99 in Medium, so substituting that size would fail the cap. The legging lacks XS and uses grouped sizes.

At $23.97 item cost, there is $6.03 of aggregate space before a $30 total, but that does **not** guarantee each item meets $10 delivered. The $9.99 bra has only one cent left for an allocated charge. Assign delivery consistently to the garments and check the per-item cap as well as the bundle total. Any nonrecoverable purchase tax must also enter actual procurement cost.

The earlier $6.99 legging anchor remains user-supplied and unverified. The practical legging candidate at $7.99 is $1 above that anchor before shipping; the unusually cheap $2.47 XS offer should not replace it as the sustainable cost assumption. These are alternatives, not verified identical UltraSculpt products.

## Margin model

Use USD, with no FX conversion. Let `R` be the sum of the two highest prices, `C` all three garment costs, `p` the actual processing percentage as a decimal, `f` the actual fixed fee, and `X` any delivery, nonrecoverable tax, return handling, or other variable cost not already included in `C`.

The return assumption is **5% of booked revenue refunded within 30 days**, return-and-rebuy, no free exchanges, and no credit for recovered inventory. This is an assumption, not measured return performance. Payment fees remain charged in the model; additional return postage belongs in `X`.

```
Payment fee = p*R + f
Return provision = 0.05*R
Contribution = R - C - p*R - f - X - 0.05*R
Margin on booked revenue = 1 - C/R - p - (f+X)/R - 0.05
65% condition: C + f + X <= (0.30-p)*R
```

Do not double-count delivery: if `C = $30` genuinely includes all delivery, include only other costs in `X`. If `C = $30` is instead three $10 item prices before delivery, add all delivery to `X`; those exact offers may also fail your per-item delivered cap. A $0 `X` calculator result is conditional, not a shipping quote.

This is contribution margin before ads and overhead, rather than accounting gross margin or net business profit. It uses booked revenue consistently as the denominator.

## Lower-priced restricted preset

Keep the earlier lower price architecture: leggings $69.95, jacket $64.95, bra $59.95, shorts $29.95, tank $27.95. **Offer only the explicitly modeled leggings + bra + shorts preset** at these prices; this is not permission for arbitrary picks.

```
R = 69.95 + 59.95 = 129.90
Free garment = shorts, retail 29.95
Observed candidate C = 7.99 + 9.99 + 5.99 = 23.97, before delivery
Planning ceiling C = 30.00, conditional on delivered costs
```

| Cost scenario | Margin after 5% reserve, before processor/extra costs | Exact condition for 65% |
|---|---:|---|
| $23.97 candidate subtotal | 76.5473% | `129.90p + f + X <= $15.00`; delivery belongs in X |
| $30 delivered ceiling | 71.9053% | `129.90p + f + X <= $8.97`; do not add delivery twice |

Each actual percentage is the table value minus `100p` minus `100(f+X)/129.90`. The preset is attractive mathematically, but the same-size sourcing gap remains unresolved.

If customers instead choose any three at these lower prices, **three tanks** yield only `2 × $27.95 = $55.90`. At $30 COGS, margin is **41.3327% before payment and extra costs**. Even restricting buyers to three different categories is insufficient: bra + shorts + tank yield $89.90 and only **61.6296%** at the $30 cost ceiling, before payment or extra costs. Category uniqueness alone does not protect 65%.

## Conditional unrestricted pricing

| Category | Proposed sale price | Non-sale price alternative |
|---|---:|---:|
| Leggings | $79.95 | $79.99 |
| Jacket | $74.95 | $74.99 |
| Sports bra | $69.95 | $69.99 |
| Shorts | $64.95 | $64.99 |
| Tank | $59.95 | $59.99 |

These preserve leggings as highest and tops/shorts as lowest. The columns are alternative price-ending conventions, not invented compare-at discounts. Calculations use the sale column. Prices are a margin scenario, not evidence customers will pay these amounts for the sourced garments.

All **35 possible three-item category compositions with repeats** were evaluated. At $10 cost per garment, **three tanks are weakest**:

```
Revenue:                 2 × 59.95 = 119.90
COGS for all three:      3 × 10.00 =  30.00
5% returns provision:                 5.995
Contribution before fees/extra:      83.905
Margin = 69.9791% - 100p - 100(f+X)/119.90
65% holds if 119.90p + f + X <= 5.97
```

Before any fixed fee or extra costs, the maximum processing rate is **4.9791%**. That is a break-even threshold for the target, not an assumed rate. Every additional $1 of unmodeled cost reduces this bundle's margin by about **0.834 percentage points**.

With a **hypothetical $4 delivery charge** outside the $30 item-cost basis, the remaining headroom for all processing and other extra costs is **$1.97**. With a hypothetical $6 delivery charge, margin falls to **64.97498% even before payment fees**. These shipping amounts are sensitivity cases, not Amazon quotes. Such item-cost cases would also exceed the $30 aggregate delivered ceiling.

For the same three tanks at the observed $9.98 item price, COGS is $29.94 and the no-delivery margin is 70.0292%; the fee-plus-delivery headroom is $6.03. That small difference does not solve shipping or size coverage.

At a 10% refunded-revenue assumption instead of 5%, the $30-cost worst case falls to **64.9791% before payment or other costs**. The proposed prices then fail 65% even with no fee. Actual return behavior matters.

If actual costs exceed the available headroom, the minimum selling price `q` of the cheapest category must satisfy:

```
q >= (3*c + f + X) / [2*(0.35-r-p)]
```

Here `c` is that category's actual per-unit landed cost and `r` the refunded-revenue rate; the denominator must be positive. Round upward to the next permitted .95 or .99 ending, then rerun every category composition. Do not impose the formula on other categories without rechecking their costs.

## Comparison with Buy 3, Get 2

To separate the offer mechanics from repricing, first hold the earlier unrestricted prices constant: leggings $89.95 / jacket $84.95 / bra $79.95 / shorts $74.95 / tank $69.95.

| Same-price worst case | B3G2: five tanks | B2G1: three tanks |
|---|---:|---:|
| Revenue | $209.85 | $139.90 |
| Cost ceiling at $10/item | $50.00 | $30.00 |
| 5% return reserve | $10.4925 | $6.9950 |
| Margin before payment/extra costs | 71.1735% | 73.5561% |
| Dollar room for payment/extra costs before 65% | $12.955 | $11.970 |

B2G1 improves the percentage at equal prices, but collects less revenue per order and leaves less dollar room for shipping and fixed fees. At selected item prices, the original practical five-item basket was above the displayed $35 Amazon threshold; a three-item basket capped at $10 each is below it. Compare actual delivery charges rather than concluding B2G1 is automatically more profitable.

## Recommendation and validation

Prefer the **leggings + bra + shorts preset** if you want to keep the lower top/short prices. If customers must choose any three, use the unrestricted schedule only after actual payment fees and delivery satisfy the displayed $5.97 headroom test at $30 cost. Keeping the earlier higher B3G2 prices provides more headroom, but willingness to pay remains unvalidated.

The sourcing conclusion has not changed: **a complete XS–XL range under $10 delivered per item is not verified**. The report does not authorize substituting sizes or styles, assuming Prime, or silently raising the cap. No products, discounts, or live prices were changed.

The calculator now supports both offers, retains the original B3G2 results, checks 35 B2G1 category combinations, and separately reports the worst of 10 distinct-category triples. Four accounting checks cover the paid-item ranking, all-item COGS, shipping and fee deductions, the B2G1 worst composition, and the original B3G2 result.

```
python bundle_margin.py --offer b2g1 --scheme unrestricted
python bundle_margin.py --offer b2g1 --scheme preset --cost-basis observed-mix
```

Add `--payment-pct ACTUAL_PERCENT --fixed-fee ACTUAL_DOLLARS --extra-cost ACTUAL_UNINCLUDED_COST` to use your actual inputs. The observed cost basis is a planning snapshot, not matching-size inventory confirmation.
