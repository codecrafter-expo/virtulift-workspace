# Celeste Weekly P&L — Canonical Spec (Aug 22 → Aug 30, 2026)

Single source of truth for the workbook and the dashboard. **Do not recompute business
logic — read `data/pnl.json`, which `build/pnl_engine.py` produces.**

> **Revision 3 — 2026-08-30. COGS IS RESOLVED.** The supplier ladder arrived as three
> Alibaba checkout screenshots (1, 2 and 5 units) and is recorded in §4. The week now has
> a signed result for the first time: a **loss**. Three further confirmed defects found by
> the COGS-integration audit are repaired (`R-09`…`R-12`, §8). §6 carries the live totals.
>
> **Revision 2 — 2026-08-30, after three independent verifier audits.** Eight confirmed
> defects were repaired. Five headline numbers in §6 moved as a result and are called out
> there. The full repair log lives on the workbook's *Assumptions & TBD Log* sheet as rows
> `R-01`…`R-08`, and §8 below summarises it.

Store: Celeste L'Amour (celestelamour.com), USD, store tz America/New_York (EDT).
Window: `2026-08-22T00:00:00-04:00` → `2026-08-31T00:00:00-04:00` (inclusive of all of Aug 30).

---

## 1. Data provenance

| Dataset | Source | Status |
|---|---|---|
| Orders (45) | Shopify Admin GraphQL, `orders(query: created_at…)`, 2 pages | Complete |
| Meta spend (66 daily campaign×adset rows) | **Windsor.ai `facebook` connector**, account `1197919442286046` | Complete |
| Supplier cost ladder | Alibaba product `_1601403086180`, supplier Yiwu Nessaj Clothing Co., Ltd. | **RESOLVED** — operator checkout screenshots at 1 / 2 / 5 units (§4) |
| Outbound shipping cost | not exposed in the Shopify Admin order payload | **STILL BLOCKED** on all 45 orders |
| Non-legging COGS (Bikers, Pants, Sports Bras, Tank Tops) | no supplier quote supplied | **STILL BLOCKED** — 8 units on 5 orders |

**Why Windsor and not the Meta Ads MCP:** the Meta Ads MCP (Ryze) returns
`Error 402 – subscription payment issue` on every call including `listAdAccounts`. That is a
billing failure, not an auth failure. Windsor.ai has the *same* ad account
(`1197919442286046`) connected, so the numbers come from the same Meta account by a
different pipe. Daily rows were re-aggregated and reconciled to Windsor's own
campaign-level totals — exact match on spend, clicks, impressions, purchases, value.

**Read-only throughout.** No writes or mutations were issued to Shopify or Meta.

---

## 2. Attribution model

45 orders resolve into four buckets:

| Bucket | Orders | Marketing cost | Rule |
|---|---|---|---|
| **Paid** | 14 | campaign cost-per-result | `utm_campaign` present and matched |
| **Organic** | 20 | `$0` (a **rule**, not a measurement) | has customer journey, `direct`, **no UTM on either the first or the last visit** |
| **Seeding/Gifted** | 8 | `$0` (a **rule**) | source app `274629623809`, $0 revenue |
| **Unattributed** | 3 | **TBD** | Shop app `3890849`, no journey data at all |

**The model is last NON-DIRECT click, not last click.** `#1040` carried a first-click Meta
UTM (campaign `…310073`, medium `Spanx`, term `120249438556070073`, referrer instagram.com)
and a *direct* last visit. A last-click-only rule filed it as Organic with $0 marketing
against $44.85 of revenue — which also violated this table's own Organic rule ("no UTM").
Its $44.85 is exactly Meta's otherwise-unmatched `…310073` / Lulu purchase on 08-24, and
adding it makes that adset reconcile perfectly. `#1040` is the only order in the window the
fallback affects.

Every `$0` marketing cost above is emitted with `marketing_cost_basis: "rule"` so a
consumer can tell a decided zero from a measured one. It is the single assumption every
green-capable order in the week rests on.

### 2.1 The campaign-name mismatch (important)

Shopify's `utm_campaign` strings do **not** byte-match the Meta campaign names. Two
distinct rewrites are in play:

| Shopify `utm_campaign` | → Meta campaign | Meta campaign id |
|---|---|---|
| `Creative Testing (Img) \| 5 Interest (Lulu/Broad/Fabeletics/Spanx/Yoga)` | `Creative Testing  \| 5 Interest (Lulu/Broad/Fabeletics/Spanx/Yoga)` | `120249400824310073` |
| `Creative Testing - Bronny Method (ABO\| 1 Adset \| TOF UGC Winners)` | `Creative Testing - (ABO\| 1 Adset \| TOF UGC Winners)` | `120249500843860073` |

The UTM carries a stale `(Img)` token and a dropped `Bronny Method` token — the classic
signature of a UTM template copied between campaigns and of a campaign renamed after its
UTMs were set.

A **third** UTM string exists in the window that this table does not need to map, and it
is what proves the `(Img)` token is *swapped between campaigns* rather than stale:
`Creative Testing | 5 Interest (Lulu/Legging/Spanx/Tights/Yoga` — **without** `(Img)` —
whose interest tail is the exact adset payload of `…630073`, the campaign whose Meta name
*does* carry `(Img)`. Reading the token literally inverts the truth. The discriminating
payload is the parenthetical tail, which is unique per campaign and maps bijectively.

**Four independent tests confirm the mapping:**

1. **Adset-name test.** The `utm_medium` values actually observed are `Lulu`, `Fabletics`,
   `Broad`, **`Spanx`** and **`Yoga`** — the earlier three-value list counted only
   last-click paid orders. `Lulu`, `Fabletics` and `Spanx` exist **only** in `…310073`;
   none exists in `…630073`, whose adsets are `Leggings, Lululemon, Pilates, Tights,
   Yoga`. (Caveat: `Lululemon` is an adset in *both* `…630073` and `…310073`, so "adsets
   are unique per campaign" is not strictly true and this test must not be leaned on
   alone. No order carries `medium=Lululemon`, so nothing breaks.)
2. **`utm_term` test — decisive, and exact.** Every UTM carries a numeric Meta object ID in
   `utm_term`. Nearest campaign by longest common prefix has a **strict unique maximum in
   all five cases**, and every term's ID family lands on the campaign whose adset roster
   contains that term's `utm_medium`. Five for five.

   | `utm_term` | medium | prefix shared | → campaign |
   |---|---|---|---|
   | `120249316275620073` | Yoga | 8 (vs 6, 6) | `…630073` |
   | `120249421485460073` | Fabletics | 7 (vs 6, 6) | `…310073` |
   | `120249438556060073` | Lulu | 7 (vs 6, 6) | `…310073` |
   | `120249438556070073` | Spanx | 7 (vs 6, 6) | `…310073` |
   | `120249500843380073` | Broad | **12** (vs 6, 6) | `…860073` |

3. **Date-alignment test.** 0 of 14 matched orders fall outside their campaign's active
   spend window. The rival mapping is refuted asymmetrically: `…630073` had zero
   impressions after 2026-08-24, yet 6 of the 7 `(Img)`-tagged orders are dated after
   that. A campaign with no impressions cannot produce a click.
4. **Volume test.** Meta's reporting timezone is **UTC−5 (America/Chicago)**, not the
   store's Eastern — solved by brute-forcing offsets against Meta's daily purchase counts
   and values, with UTC−5 the unique minimum, and pinned by `#1082` (00:45 EDT) and
   `#1083` (01:10 EDT) landing on *different* Meta days 25 minutes apart. Rebinned to
   UTC−5, **9 of 10 campaign × adset × day cells reconcile to the exact cent**, and
   `…860073` is exact in *every* cell — 6 Meta purchases, 6 Shopify orders, dollar for
   dollar.

**The old "view-through and modeled conversions" explanation of the volume gap is
REFUTED.** Both missing units are now accounted for:

- **+1 was `#1040`**, a real Shopify order the engine misfiled (see §2 above). Meta *did*
  hand it back at the order level.
- **+1 is a Meta-side CAPI duplicate of `#1078`.** `#1078` = $39.95 legging + $16.96
  sports bra + $4.90 shipping = $61.81. Meta's Fabletics 08-29 cell reads 2 purchases /
  **$44.85 = $39.95 + $4.90 exactly** — one order fired twice with the $16.96 upsell line
  missing from the event value. That is the known Meta CAPI double-count defect on this
  account, not a second order.

So `…310073` produced **8** real orders, `…860073` **6**, `…630073` **0** — 14 real paid
orders, and Meta's 15th is a phantom.

The `(Img)` campaign `…630073` spent **$39.28 and produced 0 purchases** — it is real
spend with no attributable order, which is why it lands in unallocated spend, not in a
per-order cost.

### 2.2 Cost per result

| Campaign | Spend | Meta purchases | Cost per result | Matched Shopify orders | *Alt:* cost per matched order |
|---|---|---|---|---|---|
| `…630073` Creative Testing (Img) | $39.28 | 0 | **undefined** (no results) | 0 | n/a |
| `…310073` Creative Testing \| 5 Interest | $499.65 | 9 | **$55.52** | 8 | $62.46 |
| `…860073` Creative Testing - ABO TOF UGC | $162.23 | 6 | **$27.04** | 6 | $27.04 |
| **Total** | **$701.16** | **15** | — | **14** | — |

**The canonical figure is the Meta-count one**, per this section. The alternative —
dividing the same spend by *matched Shopify orders* — is equally defensible and materially
harsher, so it is **reported** on the campaign cards and in `pnl.json`
(`cost_per_matched_order`) and deliberately **not applied**, rather than the choice being
buried. Under it `#1078` joins the certainly-unprofitable set and every other paid order
moves against you (see `BREAKEVEN.md` column `BE-alt`).

**Rounding note.** `$27.0383 → $27.04` over 6 orders assigns `$162.24` against `$162.23`
spent, so `…860073` is over-allocated by exactly **$0.01**. Kept, because rounding cost per
result to the cent is what makes the per-order figure quotable; flagged so the penny is
never mistaken for a reconciliation failure.

### 2.3 Blended CAC — both views, per the brief

- **$15.58** = $701.16 ÷ 45 orders (all orders)
- **$18.95** = $701.16 ÷ 37 revenue orders (excludes the 8 $0 seeding orders)

Per-result attribution assigns **$606.40** of the $701.16 spent. **$94.76 is
unallocated** — $39.28 of it is the 0-result campaign, and the rest is the per-result
residual against the 14 orders that actually carry a matching UTM. Do not spread it.

(Before the `#1040` repair these read $550.88 assigned / $150.28 unallocated.)

---

## 3. P&L math

Per line item, rolled to order:

```
Gross product revenue     = originalUnitPrice × qty        (originalTotalSet)
− line discount                                            (totalDiscountSet)
− order-level PRODUCT discount allocated                   (see 3.1)
= Net product revenue                                      (Σ = subtotalPriceSet)
+ shipping charged to customer, POST-discount              (shippingLine.discountedPriceSet)
− COGS (landed, from the §4 tier table)                    ← RESOLVED on 80 of 88 lines
− actual outbound shipping cost paid                       ← TBD (not in Shopify), all 45
− payment processing fees (actual)                         ← TBD on 5 orders
= Contribution before marketing
− marketing cost (cost per result)                         ← TBD on 3 orders
= NET PROFIT
```

`Contribution before marketing` is the line above marketing in this waterfall — it is
**after** COGS, outbound shipping and processing fees. It is `null` unless all three are
known; it never values an unknown at zero. Because outbound shipping is unknown on every
order, **`net_profit` is still `null` on all 45 orders and `summary.week_net_profit` is
still `null`.** What COGS unlocked is the *sign*, published as an explicit ceiling — see
§6.1. (The engine previously omitted outbound shipping
and coerced an unknown fee to `$0`, which disagreed with the workbook. Both now compute it
identically.)

### 3.1 Two discount mechanics coexist — both must be handled

This store uses **both**, and they behave differently:

- **Line-level** (e.g. `#1039`): the line's `discountedTotalSet` already nets the
  discount. `Σ discountedTotal == subtotalPrice`.
- **Order-level** (e.g. `#1049`): the line's `discountedTotalSet` does **not** reflect it.
  `lineDiscount == 0` while `totalDiscounts == 29.95`.

There is a **third** mechanic that must be stripped out first: `totalDiscountsSet` also
sums `SHIPPING_LINE` discount applications. Two orders (`#1052`, `#1055`) carry a 100%-off
free-shipping discount — `shippingLine.discountedPriceSet` is `$0.00` while
`totalShippingPriceSet` is `$4.90`. Booking the pre-discount rate as shipping revenue *and*
spreading the shipping discount across product lines moved $9.80 from product revenue into
shipping revenue the customer never paid.

```
shipping_charged       = shippingLine.discountedPriceSet          ← what was actually PAID
shipping_discount      = shippingLine.originalPriceSet − shipping_charged
product_discount       = order.totalDiscounts − shipping_discount
order_level_discount   = product_discount − Σ line.totalDiscount
allocated(line)        = order_level_discount × (line.discountedTotal / Σ discountedTotal)
net_product_revenue    = line.discountedTotal − allocated(line)
```

**Verified — and now verified at the level that can actually catch this.**
`Σ net_product_revenue = $1,145.02` reconciles exactly to the sum of `subtotalPriceSet`
**per order as well as in total**, and `$1,145.02 + $181.59 shipping + $6.88 tax =
$1,333.49`, the exact sum of `totalPriceSet` across all 45 orders.

> The old reconciliation claimed `$1,135.22 / $191.39` and was **false**. The two errors
> were equal and opposite, so the order *total* was right and a total-level check could
> never see it. The engine now asserts `Σ(line net) == subtotalPriceSet` **per order**,
> which is the check that fails on this class of bug. Downstream, the main legging's net
> revenue was understated by $9.35 and Shipping protection's by $0.45.

### 3.2 Sales tax is a pass-through

`$6.88` collected in the window. Reported in its own column. **Never revenue, never in net
profit.** Same treatment for any shipping tax.

### 3.3 Processing fees — actual, never estimated

`$42.98` in real fee records is fully attributable; a further `$8.27` is known on orders
whose fee is nonetheless **unknown in total**. **The week is charged the floor,
`$51.25 = $42.98 + $8.27`** (`summary.processing_fees_known_floor`). Charging only the
`$42.98` drops money Shopify has already reported and flatters the week by `$8.27`; that
was defect `R-10`. The rule is applied **per captured tender
leg**, not per order:

- **2 orders — no fee record at all.** `#1054` ($49.14) and `#1079` ($84.39) are captured
  via `shopify_payments` but Shopify returned no fee record; normally means not yet
  settled.
- **3 orders — split tender, one leg unpriced.** `#1062`, `#1070` and `#1072` were paid
  partly with `shop_cash`. Only the `shopify_payments` leg carries a fee record; `$27.18`
  of tender was captured with none. The engine's own policy — "captured but no fee record
  ⇒ TBD, because $0 would overstate profit" — was previously applied at order level only,
  so those legs were silently costed at $0 while the order still reported a *known* fee.
  Their fee is now TBD, with the settled portion retained as an explicit **floor**
  (`processing_fee_known_portion`).
- **8 zero-value seeding orders** correctly carry a genuine `$0` — no payment was
  captured, which is different from unknown.
- `#1076` has a `SALE / FAILURE` transaction carrying a `$1.73` fee record. It is
  correctly excluded: the fee total covers **successful** transactions only.

`AUTHORIZATION` legs are never counted — they are not money-moving, and their fee sits on
the matching `CAPTURE` (`#1078` is the example).

---

## 4. COGS — RESOLVED

### 4.1 Provenance

`https://www.alibaba.com/product-detail/_1601403086180.html` served a **slider CAPTCHA** to
both the sandboxed browser and the operator's authenticated Chrome profile on 2026-08-30,
and no Firecrawl or Bright Data MCP is connected. Solving CAPTCHAs is out of scope, so the
page was never machine-read.

The ladder was instead supplied by the **operator as three Alibaba checkout screenshots**,
at quantities **1, 2 and 5**. Supplier: *Yiwu Nessaj Clothing Co., Ltd.*; variant *Color:
Pink; Size: Xs*; quoted delivery *Sep 08 – Sep 17*.

**No supplier price was estimated, recalled, or inferred from a comparable listing**, then
or now. `config/cogs.json` is the single input; edit it and re-run
`python build/pnl_engine.py` and every downstream number updates.

### 4.2 The ladder

Each row's components reconcile to the quoted checkout total **to the cent**, and each
default-basis total divides evenly by its unit count with no rounding residue.

| units | goods | inbound shipping | import | sales tax | pay fee | credit | total paid | **landed / unit** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6.99 | 7.37 | 3.49 | 1.12 | 0.51 | −2.00 | **17.48** | **$18.36** |
| 2 | 13.98 | 9.87 | 6.96 | 2.20 | 0.93 | −2.00 | **31.94** | **$15.87** |
| 5 | 34.95 | 15.63 | 17.38 | 5.49 | 2.14 | −2.00 | **73.59** | **$14.02** |

### 4.3 The landed-cost basis — a stated decision, not a buried formula

```
landed cost per unit = (goods + inbound shipping + import charges + payment fee) / units
```

Named in `config/cogs.json` as `landed_cost_basis`, so the choice is data, not code.

| component | in? | why |
|---|---|---|
| goods (`unit_price_total`) | **in** | cost of the garment |
| inbound shipping | **in** | freight to land the goods; the primary tier driver |
| import charges | **in** | duty is an unavoidable cash cost. At $3.49 against a $6.99 item it is ~50% of goods cost — excluding it understates COGS badly |
| payment processing fee | **in** | real cash paid to acquire inventory |
| **sales tax** | **out** | US sales tax charged by Alibaba. The checkout page *itself* offers a resale exemption ("submit tax information to be verified for tax exemption"), so it is **recoverable** and is not a true cost of goods. **If the exemption is never filed it becomes a real cost** — priced in `BREAKEVEN.md` §D, where it adds $65.52 to the week |
| **−$2.00 credit** | **out** | a promotional credit, **identical at all three quantities**, that will not repeat at volume. Including it would flatter COGS by a shrinking per-unit amount ($2.00/unit at 1, $0.40/unit at 5) and would make the tier curve look steeper than it is |

Both exclusions are priced, not merely asserted: `landed_cost_sensitivity` in the config
carries all five bases and `BREAKEVEN.md` §D turns each into a week result. Every basis
produces a loss.

### 4.4 KEY FINDING — the unit price is flat; there is no volume discount

**$6.99 per piece at 1, 2 and 5 units.** The supplier offers **no quantity price break on
the goods at all**. 100% of the tier effect — $18.36 → $14.02, a 23.6% drop — is amortised
**freight, duty and payment fee**.

The brief's premise that "landed cost per unit falls as units per shipment rise" still
holds and is still material, but it is a **logistics** effect, not a sourcing win. This
matters for what can be negotiated: at the 1-unit tier, freight + duty + fee is **$11.37
against a $6.99 garment — more than the product itself**.

### 4.5 Tier assignment, and the caveat that is not resolved

**Rule as applied:** per customer order, the tier is chosen by the number of **legging**
units in that order (`productType == "Leggings"`). A 2-pack order takes the 2-unit landed
cost, not twice the 1-unit cost.

| legging units in order | orders | tier used | units |
|---:|---:|---|---:|
| 0 | 3 | n/a | 0 |
| 1 | 31 | $18.36 | 31 |
| 2 | 9 | $15.87 | 18 |
| 5 | 2 | $14.02 | 10 |
| | **45** | | **59** |

`31 × 18.36 + 18 × 15.87 + 10 × 14.02 = **$995.02**`. Every non-zero legging count in the
window is 1, 2 or 5, so **the ladder covers the week with no gaps**. The lookup fails
safe: a 3- or 4-unit order would return `None` and read TBD — it would never silently
borrow a neighbouring tier.

> **CAVEAT — unresolved, and the largest open judgement call in the COGS figure.**
> The three quotes ship to the **operator's own Chicago address**, arriving **Sep 08–17** —
> i.e. a **stock purchase to self**, landing 9–18 days *after* every order in this window.
> If inventory is in fact bought in bulk and picked from, the correct COGS is **one blended
> landed cost for the whole buy**, not a per-order tier. Separately, 6 orders in the window
> carry `AliExpress Order #…` note attributes; AliExpress is the retail dropship arm, a
> **different channel** from this Alibaba B2B quote, so part of the week may not be sourced
> at these prices at all.
>
> **Bounded, never extrapolated.** Using only the three rates actually quoted, week legging
> COGS lies in **[$827.18, $1,083.24]** (all 59 units at $14.02 → at $18.36) and the week
> result in **[−$158.22, −$414.28]** against attributed marketing. Per-order tiering
> ($995.02) sits in the upper-middle of that band. **No 59-unit price is computed anywhere
> in this project** — quoting one would be fabrication.

### 4.6 What COGS did NOT resolve

**8 physical units across 5 orders remain unsourced** — they are not covered by the Alibaba
legging quote:

| product type | units | orders |
|---|---:|---|
| Tank Tops | 3 | `#1070` (2), `#1077` (1) |
| Pants | 2 | `#1062` |
| Bikers | 2 | `#1072` |
| Sports Bras | 1 | `#1078` |

Those 5 orders carry **$259.09 of net revenue — 19.5% of the week — counted in full on the
credit side while 8 units of goods cost sit at zero.** The reported loss is understated by
whatever those units actually cost. This is surfaced explicitly as
`summary.unsourced_physical_units` and `summary.revenue_on_cogs_tbd_orders`, not buried.

`#1062`, `#1070` and `#1072` contain **zero legging units**, so filling the legging ladder
does not unblock them at all.

**`Kaching Cart Upsell Toggle` (Shipping protection, 24 units) carries an EXPLICIT $0.00**,
which is a measured decision, not a default. It ships no physical good, so its *landed*
cost is genuinely zero; its real cost is a **contingent claims liability** — replacement
shipments actually issued — tracked at week level, not as a per-unit landed cost. Realized
claims in this window are $0.00 (refunds across all 45 orders total $0.00). The tail risk
on orders placed this week remains open. **`units_total` is 91; `units_physical` is 67.**
Any per-unit goods metric must use 67.

**Known limit on every SKU split — `D-07`.** Order-level discounts are allocated pro-rata
across *every* line in the order, but 20 of the 36 discount applications this week carry
`targetSelection: "ENTITLED"` (restricted to specific products). Order and week totals are
unaffected; per-SKU splits are not. Shopify's own measured
`lineItems { discountAllocations { allocatedAmountSet } }` would settle it and was **not
requested in the extraction**. **Not fixed** in this pass — it needs a re-run of the
read-only Shopify extraction.

**Data-quality flag:** the main legging (57 units, the bulk of the week) has **no SKU set**
in Shopify — `sku: null`. SKU-level reporting keys on product title instead. Only 2 of 88
line items have Shopify's own cost-per-item populated, so that field is not a usable COGS
cross-check either.

## 5. Verdict thresholds (editable state in the dashboard, not constants)

| Verdict | Net margin | Colour |
|---|---|---|
| Profitable | > 25% | `#15935E` |
| Thin | 5–25% | `#C77D11` |
| Unprofitable | < 5% or negative | `#C0392B` |

Any order whose verdict would flip on a TBD **must not render a green pill.**

**This is still true after COGS.** Outbound shipping is unknown on **all 45** orders, so
`net_profit` is `null` everywhere and every pill still reads **`Pending inputs`**. COGS did
not turn the pills live and must not be made to.

What COGS *did* unlock is the **sign**, expressed as a strictly-separate **profit ceiling**:
every unknown held at $0. Because every unknown is a *cost*, the ceiling is an upper bound —
it can **disprove** profitability but can never establish it. On that basis **35 of 45
orders cannot be profitable at any value of the missing inputs**, with a combined ceiling of
−$505.03. The ceiling is rendered under its own label and **never colours a verdict pill**.

---

## 6. Known totals (for cross-checking any build)

```
orders                       45   (37 with revenue, 8 seeding at $0)
line items                   88
units (all quantities)       91          <- CHANGED (was 88, which was the line count)
units (physical goods)       67          <- NEW (24 units are shipping protection)
gross product revenue        $2,331.28
product discounts            $1,186.26   <- CHANGED (was 1,196.06; 9.80 was shipping)
shipping discounts           $    9.80   <- NEW
net product revenue          $1,145.02   <- CHANGED (was 1,135.22)
shipping charged (paid)      $  181.59   <- CHANGED (was 191.39, the PRE-discount rate)
total net revenue            $1,326.61   (unchanged)
sales tax (pass-through)     $    6.88   (unchanged)
refunds                      $    0.00   (unchanged)
processing fees (known)      $   42.98   (5 orders TBD)
  further known on TBD orders$    8.27   (settled legs of those 5)
processing fees CHARGED      $   51.25   <- the FLOOR, 42.98 + 8.27. R-10.
legging units                      59    <- NEW
legging COGS (landed)        $  995.02   <- NEW  (31u@18.36 + 18u@15.87 + 10u@14.02)
total COGS known             $  995.02   <- NEW  (line level; see R-09)
COGS resolved on                40 / 45 orders
unsourced physical units            8    <- NEW  (Bikers/Pants/Sports Bras/Tank Tops)
revenue on those 5 orders    $  259.09   <- NEW  (counted in full, goods cost at $0)
Meta spend                   $  701.16   (unchanged)
  attributed per-result      $  606.40   <- CHANGED (was 550.88)
  unallocated                $   94.76   <- CHANGED (was 150.28)
blended CAC  /45 orders      $   15.58   (unchanged)
blended CAC  /37 revenue     $   18.95   (unchanged)
AOV (revenue orders, ex-tax) $   35.85   <- CHANGED (was 36.04, which included sales tax)
attribution mix              Paid 14 / Organic 20 / Seeding 8 / Unattributed 3

WEEK PROFIT CEILING           -$326.06   <- NEW  (attributed marketing $606.40)
WEEK PROFIT CEILING (full)    -$420.82   <- NEW  (full Meta spend $701.16)
week net profit                  null    <- genuinely unknown; outbound shipping
```

**Five things moved on the Revision 2 repair pass** (Revision 3 then added the COGS,
fee-floor and week-result lines above). Read this before comparing to an older build:

| # | Was | Now | Why |
|---|---|---|---|
| 1 | net product revenue $1,135.22 / shipping $191.39 / discounts $1,196.06 | **$1,145.02 / $181.59 / $1,186.26** | Shipping was read pre-discount while the shipping discount was allocated onto product lines. The two errors cancelled, so **total net revenue is unchanged at $1,326.61** and every order total was always right. §3.1. |
| 2 | AOV $36.04 | **$35.85** | AOV averaged the *tax-inclusive* order total. Sales tax is never revenue. §3.2. |
| 3 | attributed $550.88 / unallocated $150.28, mix 13/21/8/3 | **$606.40 / $94.76, mix 14/20/8/3** | `#1040` had a first-click Meta UTM and a direct last visit; last-click-only misfiled it as Organic. §2. |
| 4 | processing fees known $51.25, 2 TBD | **$42.98, 5 TBD (+$8.27 known on those)** | Three split-tender orders had an unpriced `shop_cash` leg silently costed at $0. **No fee record was lost** — $42.98 + $8.27 = $51.25, and Revision 3 charges that $51.25 floor to the week (`R-10`). §3.3. |
| 5 | units 88 | **91 (67 physical)** | 88 was the *line-item* count. `pnl.json` was right; this document was wrong, and it contradicted its own tier table (now §4.5: 59 legging + 32 non-legging = 91). |

**Unchanged and re-verified:** 45 orders, 88 line items, gross product revenue $2,331.28,
total net revenue $1,326.61, sales tax $6.88, refunds $0.00, Meta spend $701.16, both
blended CAC views.

### 6.1 The week result — a FLOOR on the loss, not a point estimate

```
  total net revenue                       1,326.61
− processing fees (floor)                    51.25
− COGS known (59 legging units)             995.02
− marketing                                 606.40   (attributed per result)
                                        ──────────
= WEEK PROFIT CEILING                      −326.06
                        (−420.82 charging the full $701.16 that left the bank)
```

Emitted by the engine as `summary.week_profit_ceiling` /
`summary.week_profit_ceiling_full_spend`, with all six fee × marketing combinations in
`summary.week_profit_scenarios`. **`summary.week_net_profit` is `null` and stays null.**

**These are CEILINGS on profit — FLOORS on the loss.** Three real costs are held at $0:

| excluded | direction | size |
|---|---|---|
| outbound shipping on all 45 orders | always a cost | every $1.00/order adds **$45.00** to the loss. `#1062` shipped First Class Package International; `#1074`/`#1079` ship 5 units each |
| 8 unsourced physical units | always a cost | unknown; the 5 orders holding them contribute $259.09 of counted revenue |
| the unsettled portion of 5 processing fees | always a cost | ≥ $0 on top of the $51.25 floor |

A fourth item points the same way but is a **judgement call, reported not applied**: the
cost-per-result denominator in §2.2 divides `…310073`'s spend by Meta's **9** purchases,
one of which §2.1 establishes is a **CAPI phantom**. On the matched-order denominator the
week is **−$381.58** (`summary.marketing_cost_matched_order_basis`, $661.92).

**Every construction is a loss.** Across all five landed-cost bases and all four marketing
treatments in `BREAKEVEN.md` §D, no cell is positive. The single most favourable
construction in the entire matrix — cheapest basis, attributed-only marketing, no outbound
shipping, 8 units free — is **−$92.14**, and that basis drops $3.49/unit of import duty on
a $6.99 garment, so it is indefensible.

**The week breaks even at a landed cost of $9.73 per legging unit against full spend. The
leggings cost $16.86 blended — 73% over.** Even at $14.02, the cheapest rate the supplier
has ever quoted, the week still loses $252.98. Marketing alone is **52.9%** of net revenue.
See `BREAKEVEN.md` for the per-order table and the lever analysis.

---

## 7. Other-channel spend

Windsor has only the `facebook` connector attached to this workspace. **No TikTok or
Google Ads connector is present**, so if spend ran on those channels in this window it is
**not** captured here. Flagged rather than ignored — see the Assumptions sheet.

---

## 8. Repair log (2026-08-30)

Three independent verifiers audited this build. Every **confirmed** defect below is fixed
in code; the full log with impact and resolver is on the workbook's *Assumptions & TBD Log*
sheet as `R-01`…`R-08` and `D-07`…`D-09`.

| ID | Defect | Fixed in |
|---|---|---|
| `R-01` | **Material.** Shipping read pre-discount; shipping discounts allocated onto product lines. Product/shipping split, every SKU margin, and the §3.1 reconciliation claim were wrong. | `pnl_engine.py`, workbook, dashboard, §3.1 |
| `R-02` | AOV averaged the tax-inclusive order total. | `pnl_engine.py`, workbook, dashboard |
| `R-03` | `#1040` misfiled as Organic; the model is now last **non-direct** click. | `pnl_engine.py`, §2 |
| `R-04` | `contribution_before_marketing` coerced an unknown fee to `$0` and omitted outbound shipping. | `pnl_engine.py`, §3 |
| `R-05` | `marketing_pct_of_net_rev` used a different denominator from the summary headline. | `pnl_engine.py`, workbook |
| `R-06` | Silent zeros: the engine's money reader defaulted absent fields to `$0`; the dashboard rendered an all-unknown ad cost and CAC as `$0.00`. | `pnl_engine.py`, `App.jsx` |
| `R-07` | SKU pills could go green on product-contribution margin, which excludes marketing and outbound shipping. | `lib/verdict.js` |
| `R-08` | `CampaignCard` crashed on a null ROAS. | `CampaignCard.jsx` |
| `D-03` | `units 88` was the line-item count. | §6 (now 91 / 67 physical) |
| `D-04` | The volume-gap explanation was refuted; both units are now accounted for. | §2.1 |
| `D-08` | Split-tender `shop_cash` legs silently costed at `$0`. | `pnl_engine.py`, §3.3 |
| — | 8 workbook label cells beginning `"= "` were saved as broken formulas and would have opened as errors in Excel. | `build_workbook.py` |

### 8.1 Revision 3 repairs (COGS-integration audit)

| ID | Defect | Fixed in |
|---|---|---|
| `R-09` | **Ship-blocking.** An order mixing a *priced* legging with an *unsourced* non-legging (`#1077`, `#1078`) had its whole `cogs` nulled, so `Σ orders[].cogs` = **$958.30** while the true known total is **$995.02**. Two live artifacts carried two different week COGS. Orders now also emit `cogs_known_portion` (a floor) and `cogs_tbd_units`. | `pnl_engine.py` |
| `R-10` | The week headline charged `processing_fees_known` $42.98 and dropped the **$8.27 Shopify had already reported** on the settled legs of the 5 unsettled orders — disagreeing with `BREAKEVEN.md`, in the flattering direction. The floor `$51.25` is now the charged figure everywhere. | `pnl_engine.py`, §3.3, §6, workbook, dashboard |
| `R-11` | `summary` carried **no** `total_cogs` and **no** week profit field, and `campaigns[].net_profit_note` still read *"Blocked on COGS ladder."* after the ladder resolved. **The headline was not derivable from `data/pnl.json` by any consumer** — it existed only in prose. `summary` now emits `total_cogs_known`, `week_profit_scenarios`, `week_profit_ceiling*`, `week_net_profit` (null, with a note), and the campaign note is rewritten. | `pnl_engine.py` |
| `R-12` | `build/breakeven.py` read only `pnl.json`, so it could state a break-even but could not compare it to what the goods actually cost. It now also reads `config/cogs.json`. | `breakeven.py`, `BREAKEVEN.md` |

**Explicitly verified as CORRECT by the Revision 3 audit** (recomputed independently, not
assumed): ladder arithmetic to the cent at all three tiers; tier assignment on all 45
orders with no silent fallback; $995.02 with no rounding drift; the full revenue chain;
sales tax absent from every profit path on both the Shopify and the Alibaba side; the 8
gifted units carrying full COGS against zero revenue; and no marketing double-count.

### 8.2 Confirmed but deliberately NOT changed

Each is documented rather than silently carried:

- `D-07` **Order-level discounts are allocated pro-rata across lines they may not
  entitle.** 20 of 36 discount applications are `ENTITLED`. The measured fact
  (`lineItems.discountAllocations`) exists in the Shopify Admin API but was not requested
  in the extraction, and the Shopify MCP did not connect in the repair session. Order and
  week totals are unaffected; every SKU split is provisional until re-extracted.
- **Cost per result stays Meta-count-based** (§2.2). The matched-order alternative is
  reported, not applied — the choice is a judgement call, not a defect.
- **The `$0.01` over-allocation on `…860073`** is a rounding artifact of `$27.0383 →
  $27.04` and is kept so the per-order figure stays quotable. Flagged in §2.2.
- **`outbound_shipping_cost_paid` is still one scalar for all 45 orders** — but its basis
  is now an explicit input (`per_order` | `per_physical_unit`) rather than an assumption,
  because two orders ship 5 units. `#1062` shipped First Class Package International and
  will still be understated by any single domestic scalar; flagged, not invented.
- **The unsourced 8 units are not excluded from the week.** Their orders' $259.09 of
  revenue is counted while their goods cost is absent, which is arithmetically identical
  to costing them at zero. Excluding those orders wholesale would distort the revenue
  chain instead, so the gap is **named and quantified**
  (`summary.unsourced_physical_units`, `summary.revenue_on_cogs_tbd_orders`) rather than
  papered over. Every published week figure is labelled a ceiling because of it.
- **Per-order tiering is retained** (§4.5) despite the delivery-window evidence for a bulk
  buy, because it is what the brief specified. The alternative is **bounded** with quoted
  rates only — week COGS ∈ [$827.18, $1,083.24] — and never extrapolated to a 59-unit
  price.
- **The gifted orders are costed at the 1-unit tier** ($146.88). If seeding shipped as one
  batch the best-quoted floor is 8 × $14.02 = $112.16, so that slice may be **overstated by
  at most $34.72** — the only component found that pushes the loss the *wrong* way, an
  order of magnitude smaller than the understatements above.
- `D-09` **The organic orders cluster suspiciously** (`#1056`–`#1061`, six orders in 43
  minutes). There is no evidence they are paid — Meta's purchases are fully accounted for
  — so attribution is untouched. Flagged for a fraud / duplicate / test-order review.
