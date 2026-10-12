# Keepa sourcing pipeline

Qualifies Amazon ASINs on **price durability** — whether a cheap price is real or a
clearance spike. This is the gap [RESEARCH.md](../RESEARCH.md) could not close by hand.

The anchor case: the B3 sports bra is **$3.99 in XS** (`B0F79VMRCJ`) and **$18.90 in M**
(`B0F79Y6L8Y`). A one-shot price read returns both as facts. A 90-day average does not.

## Setup

Needs a Keepa API key and nothing else — stdlib only, no pip install.

```bash
export KEEPA_API_KEY=your_key_here
```

On Windows PowerShell: `$env:KEEPA_API_KEY = "your_key_here"`

Every command accepts `--dry-run`, which prints the exact request and a token
estimate without sending anything. Use it first.

## Two stages, because they cost very different amounts

### 1. `discover` — find candidates (cheap)

```bash
python sourcing.py discover --dry-run
python sourcing.py discover --limit 2000 --out candidates_keepa.csv
```

Product Finder, **10 tokens + 1 per 100 ASINs**. A 2,000-ASIN sweep costs about
**30 tokens**.

The important part is that the durability test runs *inside the query*:

| Filter | Why |
|---|---|
| `avg90_NEW_lte` | the 90-day average must itself be under the cap — this is what rejects clearance listings before we pay to read them |
| `current_NEW_lte` | and it must still be buyable now |
| `outOfStockPercentage90_lte` | a size we cannot reliably buy is not a supply chain |
| `deltaPercent90_NEW_lte` | reject anything currently >35% below its own average — a promotion we cannot count on |

So clearance rejection costs tens of tokens, not thousands.

### 2. `qualify` — score price history (1 token per ASIN)

```bash
python sourcing.py qualify --seeds seeds.csv --out qualified.csv
python sourcing.py qualify --asins B0F79VMRCJ,B0CBS1RSBD --days 90
```

Run this on the `discover` output or on `seeds.csv`, never on a raw search.
Add `--with-variations` to expose child ASINs (sizes), but note Keepa requires the
`offers` parameter for that, costing **+6 tokens per ASIN**.

Output is ranked sourceable-first and written to CSV. **Bulk rows go to disk, not
into an agent's context window** — that is the whole point of the file-based design.

## Verdicts

| Verdict | Meaning |
|---|---|
| `DURABLE` | 90-day average and current price both at or under the target. Sourceable. |
| `MARGINAL` | Durable, but sits between target ($10) and cap ($12). |
| `PRICED_UP` | Average is fine; the current offer is above the cap. Worth watching. |
| `CLEARANCE_SPIKE` | **Cheap now, normally above the cap. Do not source.** The B3 bra case. |
| `OVER_CAP` | Genuinely too expensive. |
| `UNSTABLE_STOCK` | Out of stock too often to source. Checked *before* price. |
| `UNKNOWN` | Not enough history to judge. |

Gates default to the `celeste-fulfillment-queue` values: **$10 target, $12 hard cap,
20% max out-of-stock**. Override with `--target`, `--cap`, `--oos-max`.

## Files

| File | Role |
|---|---|
| `durability.py` | Pure scoring: time-weighted averages, verdicts, ranking. No network. |
| `keepa_client.py` | Token-aware API client; handles 429 by waiting on `refillIn`. |
| `sourcing.py` | The `discover` / `qualify` CLI. |
| `seeds.csv` | 45 ASINs: 30 from the Sep 24 benchmark + 15 from RESEARCH.md. |
| `test_durability.py`, `test_sourcing.py` | 43 tests, no key needed. |

```bash
python -m unittest discover -p "test_*.py"
```

## Implementation notes worth keeping

- **Averages are time-weighted.** Keepa appends a history point only when a value
  changes, so a naive mean over data points overweights volatile days. A listing at
  $20 for 89 days and $2 for one day averages **$19.80**, not $11.
- **Out-of-stock intervals are excluded** from the average, so the figure is the price
  *while purchasable* rather than one dragged down by gaps.
- **`-1` is not a price**, it means no offer existed in that interval.
- **Keepa time** is minutes since 2011-01-01 UTC, offset `21564000`. The epoch is
  asserted in the tests.
- **csv index 1 (NEW)** is used, not index 0 (AMAZON), because most candidates are
  third-party sellers and index 0 misses them entirely.
- **Unused tokens expire after 60 minutes** and exhaustion returns HTTP 429.

## Before a large run

`ROOT_CATEGORY_CLOTHING = 7141123011` (Clothing, Shoes & Jewelry) is **unverified**.
Amazon renumbers category nodes, and a wrong node silently returns nothing rather than
erroring. Confirm it against Keepa's `/category` endpoint before a wide sweep, or run
`discover` with a small `--limit` first and check the hit count looks sane.

## Scope

Read-only against Keepa. Touches no Shopify store, cart, order, theme, or AutoDS
state. Amazon sweeps do not touch the Celeste storefront, so the `CelesteQAbot`
user-agent rule does not apply here.
