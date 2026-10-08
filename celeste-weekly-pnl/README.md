# Celeste Weekly P&L — Aug 22 → Aug 30, 2026

A read-only weekly profit-and-loss build for **Celeste L'Amour** (celestelamour.com, USD,
store timezone America/New_York). It pulls 45 Shopify orders and Meta ad spend, applies a
documented attribution model and a supplier landed-cost ladder, and emits one canonical
JSON that three consumers render: a **Markdown spec**, an **Excel workbook**, and a **React
dashboard**.

**Window:** `2026-08-22T00:00:00-04:00` → `2026-08-31T00:00:00-04:00` (all of Aug 30 included).

---

## The result, in one paragraph

The week is a **loss**. Against $1,326.61 of net revenue, the business paid $995.02 for the
59 legging units it sold, $51.25 in known payment processing, and $701.16 to Meta. The week
**breaks even at a landed cost of $9.73 per legging unit; the leggings cost $16.86 blended
— 73% over**. The published figure is **−$326.06** charging only attributed marketing, or
**−$420.82** charging the full Meta spend that actually left the bank. Both are **ceilings
on profit, i.e. floors on the loss**: outbound shipping is still unknown on all 45 orders
and 8 physical units are still unsourced, and both of those are costs. `net_profit` is
therefore `null` everywhere, deliberately.

Full analysis in **`BREAKEVEN.md`**; canonical logic in **`SPEC.md`**.

---

## The one rule this project runs on

> **Never invent a number.** An unknown is emitted as `null` and renders as **TBD** — never
> as `$0.00`, never as an estimate, never as a value inferred from a comparable. Where a
> partial fact exists it is published as an explicit **floor** (`processing_fee_known_portion`,
> `cogs_known_portion`) and is never substituted for the unknown total.

Corollaries enforced in code:

- **Sales tax is a pass-through.** It has its own column and never touches revenue, AOV or
  profit — on the Shopify side *or* in the supplier landed cost.
- **A ceiling can disprove profitability but never establish it.** Every figure computed
  with an unknown held at $0 is labelled a *ceiling* and never colours a verdict pill.
- **The ladder is never extrapolated.** Only 1, 2 and 5 units were quoted. No 59-unit price
  is computed anywhere; alternatives are *bounded* by quoted rates instead.

---

## Regenerate everything

Windows, PowerShell or Git Bash, from the project root. Python is `python` (not `python3`).

```bash
python build/pnl_engine.py        # data/pnl.json          — the canonical artifact
python build/breakeven.py         # BREAKEVEN.md
python build/build_workbook.py    # celeste-weekly-pnl-2026-08-22_to_2026-08-30.xlsx
python build/verify_formulas.py   # live-evaluates the workbook's formulas (31 assertions)

cd dashboard && npm install && npm run build     # dashboard/dist/
```

**Order matters.** `pnl_engine.py` writes `data/pnl.json`; everything else reads it. Run it
first after any edit to `config/cogs.json`.

Dev server for the dashboard: `npm run dev` in `dashboard/`.

### If you change one thing, change it here

`config/cogs.json` is the **only** file you should need to edit to move the numbers. It is
the single source of truth for supplier cost, the landed-cost basis, and outbound shipping.
Re-run the four commands above and every downstream figure updates. Do not hand-edit
`data/pnl.json`, `BREAKEVEN.md`, or the workbook — they are generated.

---

## What each file is

### Inputs — hand-maintained

| file | what it is |
|---|---|
| `config/cogs.json` | **The only editable input.** Supplier tiers, the named `landed_cost_basis`, the sensitivity matrix, non-legging COGS (`null` = TBD), outbound shipping cost **and its basis**, and the provenance/caveat prose. |
| `data/orders_all.json` | 45 orders, Shopify Admin GraphQL, 2 pages. Read-only extraction; no mutations were ever issued. |
| `data/orders_p1.json`, `data/orders_p2.json` | The two raw pages `orders_all.json` was assembled from. Kept for audit. |
| `data/meta.json` | 66 daily campaign × adset spend rows from the **Windsor.ai** `facebook` connector, account `1197919442286046`. |

### Code

| file | what it does |
|---|---|
| `build/pnl_engine.py` | **The only place business logic lives.** Attribution, discount mechanics, fee policy, COGS resolution, the P&L waterfall. Writes `data/pnl.json`. Carries per-order and week-level reconciliation `assert`s that fail the build rather than emit a wrong number. |
| `build/breakeven.py` | Reads `pnl.json` + `cogs.json`, writes `BREAKEVEN.md`. Recomputes no business logic — pure arithmetic rearrangement. |
| `build/build_workbook.py` | Reads `pnl.json` + `cogs.json`, writes the `.xlsx`. Ships a `verify()` suite (53 assertions) covering structure, formulas and narration. |
| `build/verify_formulas.py` | Evaluates the workbook's formulas with the independent `formulas` package and compares them to the engine. openpyxl writes no cached values, so this is the only proof the spreadsheet computes what it claims. |
| `build/write_meta.py` | Rebuilds `data/meta.json` from the Windsor extraction. |
| `dashboard/` | Vite + React + Recharts. Reads `pnl.json` at build time. `src/lib/week.js` holds the profit-ceiling derivation; `src/lib/verdict.js` holds the pill logic (which the ceiling deliberately does **not** feed). |

### Outputs — generated, do not hand-edit

| file | what it is |
|---|---|
| `data/pnl.json` | **The canonical artifact.** `summary`, `orders`, `line_items`, `skus`, `campaigns`, `meta_daily`. Every published figure must be derivable from this file. |
| `SPEC.md` | Canonical logic and the repair log. Revision 3. Hand-maintained, but it documents the engine rather than duplicating it. |
| `BREAKEVEN.md` | Generated. Break-even vs actual landed cost, per order and per week; the sensitivity matrix across all five bases; the lever analysis. |
| `celeste-weekly-pnl-2026-08-22_to_2026-08-30.xlsx` | Generated. Supplier tiers are live input cells; landed cost and every downstream COGS figure are **formulas over them**, so editing a component cell moves the whole book. Two-layer validation fires loudly if the ladder stops reconciling. |
| `dashboard/dist/` | Generated static build. |

---

## Reading `data/pnl.json`

The fields most likely to be misread:

| field | meaning |
|---|---|
| `summary.total_cogs_known` | **$995.02.** The line-level total — authoritative. |
| `summary.total_cogs_order_level_sum` | **$958.30.** `Σ orders[].cogs`, which is **smaller** because an order mixing a priced legging with an unsourced item is nulled wholesale. Published only so the $36.72 gap is explainable. **Do not use it as week COGS.** |
| `orders[].cogs` | `null` unless *every* line on the order is priced. |
| `orders[].cogs_known_portion` | A **floor** — what is already priced on that order. `$18.36` on `#1077` and `#1078`. Never a substitute for `cogs`. |
| `summary.processing_fees_known_floor` | **$51.25** = `$42.98` fully-known + `$8.27` known on the settled legs of the 5 unsettled orders. This is what the week is charged. |
| `summary.week_profit_ceiling` | **−$326.06.** A ceiling on profit / floor on loss. |
| `summary.week_net_profit` | **`null`, and correct.** Outbound shipping is unknown. |
| `summary.week_profit_scenarios` | All six fee × marketing combinations, each with its basis named. |
| `orders[].marketing_cost_basis` | `"rule"` means a **decided** $0, not a measured one — the 20 Organic and 8 Seeding orders. |

---

## What is still TBD, and what resolves it

| open input | blocks | resolved by |
|---|---|---|
| **Outbound shipping cost** (`outbound_shipping_cost_paid` + `outbound_shipping_cost_basis`) | **all 45 orders.** The single reason no order and no week has a real `net_profit`. | The carrier invoice / shipping bill for the window. **Set the basis first:** a per-unit figure entered under a `per_order` basis understates the two 5-unit orders (`#1074`, `#1079`) 5×, and `#1062` shipped First Class Package International, which no single domestic scalar covers. Every $1.00/order adds $45.00 to the loss. |
| **Non-legging COGS** — Bikers, Pants, Sports Bras, Tank Tops | 8 physical units on 5 orders (`#1062`, `#1070`, `#1072`, `#1077`, `#1078`) carrying **$259.09 of counted revenue**. | A supplier quote for those four product types. Filling the legging ladder does **not** unblock them; `#1062`/`#1070`/`#1072` contain zero legging units. |
| **5 unsettled processing-fee legs** | the exact fee. `$51.25` is already known as a floor. | Shopify payouts, once settled. `#1054` and `#1079` have no fee record at all; `#1062`, `#1070`, `#1072` have an unpriced `shop_cash` leg. |
| **Marketing cost on `#1062`, `#1070`, `#1072`** | their net profit. | **Not resolvable from this dataset** — Shop-app orders carry no customer-journey data. |
| **Per-order vs blended sourcing** (`tier_assignment_caveat`) | which sensitivity column is right. | Confirmation of whether inventory is bought per-order or in bulk and picked. The quotes ship to the operator's own address *after* this window, which is evidence for bulk. Bounded either way: week COGS ∈ **[$827.18, $1,083.24]** using only quoted rates. |
| **`D-07` — entitled discount allocation** | every **per-SKU** split (order and week totals are unaffected). | A re-run of the read-only Shopify extraction requesting `lineItems { discountAllocations { allocatedAmountSet } }`. 20 of 36 discount applications are `ENTITLED` but are currently allocated pro-rata across all lines. |
| **Non-Meta ad spend** | any channel other than Meta. | A TikTok or Google Ads connector. Windsor has only `facebook` attached, so spend on other channels in this window is **not captured here**. |

Known-and-decided, not TBD: **shipping protection carries an explicit $0.00 landed cost**
(it ships no physical good; its real cost is a contingent claims liability tracked at week
level, and realized claims this window are $0.00 because refunds total $0.00). The 8 gifted
orders carry **$146.88 of real COGS against $0.00 of revenue** — a decided marketing cost,
not a leak.

---

## Known limits worth stating out loud

- **The Meta Ads MCP is unusable on this account** (`Error 402 – subscription payment
  issue` on every call, including `listAdAccounts`). Spend comes from Windsor.ai, which has
  the *same* ad account connected — same numbers, different pipe, reconciled to Windsor's
  own campaign totals.
- **Shopify `utm_campaign` strings do not byte-match Meta campaign names.** The mapping is
  evidence-based and defended by four independent tests in `SPEC.md` §2.1. Reading the
  floating `(Img)` token literally inverts the truth.
- **One of Meta's 15 reported purchases is a CAPI phantom** (a duplicate of `#1078` with the
  $16.96 upsell line missing). Cost-per-result still divides by Meta's count, per SPEC §2.2;
  the harsher matched-order alternative is *reported* (`−$381.58`) and deliberately not
  applied.
- **The main legging has no SKU set in Shopify** (`sku: null`) across 57 units. SKU
  reporting keys on product title. Only 2 of 88 line items have Shopify's cost-per-item
  populated, so that field is not a usable COGS cross-check.
- **The supplier page was never machine-read.** The ladder comes from operator-supplied
  checkout screenshots because the page served a slider CAPTCHA to both the sandboxed
  browser and the operator's own authenticated Chrome profile.
