# Amazon sourcing data tooling — assessment, 12 October 2026

Scope: what tool should drive Amazon legging sourcing at volume. Written against the
gaps in [RESEARCH.md](RESEARCH.md), which qualified 15 candidates by hand and could not
confirm per-size prices, stock, or standalone delivery.

**Verdict in one line:** the Amazon Product Search MCP / SearchAPI class of tool solves a
problem we do not have (breadth of search-page data) and does not solve the one we do
(per-child-ASIN price durability and live stock). Do not make it the engine.

## 1. What we already have — check before buying anything

| Asset | What it holds | Where |
|---|---|---|
| **30 benchmark ASINs** | What survived of a 2026-09-24 sweep: pack-tier pricing plus 6 re-verified tier winners | `Downloads/Celeste_Pricing_Unit_Economics.xlsx`, sheets 5-6 |
| **15 qualified candidates** | Source-linked, with the exact price/size failures preserved | `candidates.csv` |
| **Vetted sourcing seeds** | GAYHAY `B082QQDVHL`, FULLSOFT `B08K987KMM`, HLTPRO `B0DB2GCLVY` | Sep 24 benchmark |
| **Live Amazon supply path** | AutoDS, already paid for, already the Amazon-to-Shopify route | `Desktop/celeste-fulfillment-queue/` |

**Correction, checked 2026-10-12:** the Sept sweep's headline was "563 cleaned listings
from 746 unique ASINs across 22 search sweeps", but **the raw 746-ASIN dataset did not
survive**. The workbook retained only the 30 benchmark and tier-winner ASINs, and no raw
sweep file exists in Downloads or on the Desktop. Searching for one found a 2.4 MB
`full copy.txt` whose 89 ASIN-shaped matches are ULID fragments from an AI prompt dump,
not ASINs.

So breadth is a **smaller** asset than the workbook's provenance note implies: 45 usable
seed ASINs, not 746. Discovery has to be re-run — which is an argument for a tool with a
catalogue-wide filter rather than another browser sweep, since a repeat browser sweep
would again leave nothing durable behind.

## 2. The real bottleneck, stated precisely

On Amazon apparel **every size and colour is its own child ASIN**. Our own data proves it
and proves why it matters:

- B3 sports bra, black **XS** = `B0F79VMRCJ` at **$3.99**
- Same bra, black **M** = `B0F79Y6L8Y` at **$18.90**

A 4.7x price spread across two sizes of one garment. Two consequences:

1. **"Variant pricing" is not a special API feature.** It is just fetching the child ASINs.
   Any tool that returns a variation list plus per-ASIN price covers it. Paying a 2-3x
   credit surcharge for a `variant_prices` parameter is paying for convenience, not data.
2. **A single price reading is worthless without history.** The $2.47 Amazon Essentials
   legging (L1, XS) and the $3.99 bra are liquidation prices on end-of-life sizes. A
   scraper returns them as facts. Nothing in a one-shot read distinguishes a durable
   $7.99 from a clearance $2.47 that vanishes next week — and RESEARCH.md already flags
   this as "clearance-like pricing" without being able to prove it either way.

**Price history per child ASIN is the missing data.** That is the whole gap.

## 3. Why the SearchAPI / Amazon-MCP class is the wrong engine

Not because it does not work — it does, and SearchAPI.io, Rainforest, Canopy and the
community MCPs wrapping them all return clean Amazon search JSON. Three specific reasons:

**a. Wrong data layer.** Search endpoints return title, price, rating, review count,
ASIN, Prime flag. That is what the Sept sweep already captured 746 times. They do not
return per-size stock or price history.

**b. Context-window economics — the decisive one.** Every MCP response is injected into
the conversation. At roughly 300-400 tokens of JSON per listing, the existing 563-listing
set is ~200k tokens. Piping a sweep through MCP burns the window on data the model should
never have to read. **MCP is correct for N of about 10 interactive lookups. Bulk work
belongs in a file.** This is the structural reason "go through as many products as
possible" fails through an MCP, independent of which vendor is behind it.

**c. Proxy risk.** A third-party MCP wrapping a paid API stacks a margin on the
underlying vendor and inherits their rate limits, ToS and uptime. Fine for convenience,
poor as infrastructure.

Keep one of these connected for ad-hoc "what is this ASIN at right now". Do not build on it.

## 4. The architecture that scales

```
discovery query  ->  script  ->  SQLite/CSV on disk  ->  aggregate + rank in code
                                                              |
                                                       top N summary only  ->  context
```

Rules:
- Bulk rows never enter the conversation. Only ranked summaries do.
- Child-ASIN expansion and history live in the same table, keyed on parent ASIN.
- Re-runs diff against the last snapshot, so a vanished clearance price is visible as a
  change rather than silently re-read as truth.

If Apify is the chosen backend, its shape already fits: an actor writes to an Apify
dataset (off-context) and `get-dataset-items` with `fields=` and `limit` pulls slices.
Note the Apify connector currently exposes **no Amazon actor** — only a Twitch
downloader plus run/dataset tools. An Amazon actor must be added to the connector's tool
list before it is callable.

## 5. Options ranked for our actual gap

| Option | Fits the gap? | Status | Note |
|---|---|---|---|
| **Keepa** | **Yes — the only one that does** | Not connected, ~EUR 49/mo entry | 1 token per ASIN *with full price history*; Product Finder filters the catalog by category/price/rating/BSR. Directly kills the clearance trap. |
| **AutoDS** | Yes, for the live half | **Already paid for**; MCP in registry, not connected | Continuous price + stock monitoring on source ASINs is the structural fix for "the price disappeared". Its MCP exposes `get_winning_products`, `get_similar_products`, `list_products`. |
| **Helium 10** | Yes, for breadth | Not connected | Black Box queries Amazon's whole catalogue by filter — the genuine "as many products as possible" tool, vs. scraping search pages. |
| **Apify** | Partly | **Connected**, no Amazon actor | Zero new signup; needs one config change. Per-product billing. |
| Rainforest / Canopy | Partly | Not connected | Live offer + delivery confirmation on a final shortlist. Rainforest surcharges variant fields; Canopy advertises flat $0.01/req. |
| SearchAPI-proxy MCP | **No** | — | See section 3. |
| Browser sweep | Breadth only | Free, used in Sept | What produced the 746 ASINs. Does not scale to repeat runs and cannot see history. |

Pricing above is from vendor and third-party comparisons that disagree with each other and
shift; confirm on each vendor's own pricing page before committing. Keepa token costs are
from its official docs; the Product Finder page is authoritative for its own cost.

## 6. Recommendation

**Selected 2026-10-12: Keepa.** Built in [`keepa/`](keepa/) — see its
[README](keepa/README.md). Status: code complete, 43 tests passing, awaiting an API key.

1. **Discovery via Keepa Product Finder,** not a search scraper. The decisive find is
   that Product Finder filters on `avg90_NEW_lte`, `deltaPercent90_NEW_lte` and
   `outOfStockPercentage90_lte` — so the durability test runs *inside the query*.
   Clearance listings are rejected before we pay to read them, for ~30 tokens per
   2,000 ASINs instead of ~2,000.
2. **Depth on the survivors:** 1 token per ASIN for 90-day history, scored into
   DURABLE / CLEARANCE_SPIKE / UNSTABLE_STOCK / OVER_CAP. Add `--with-variations` for
   child ASINs, at +6 tokens each, only where sizes actually matter.
3. **Seed set:** the 45 surviving ASINs (30 benchmark + 15 candidates) go through
   `qualify` first, for ~45 tokens. That alone settles whether the $3.99 bra and $2.47
   legging in RESEARCH.md were real prices.
4. **Live operation:** AutoDS monitoring once SKUs are chosen, since it is already the
   fulfilment path.
5. **Architecture:** file-based, per section 4. Keep MCP for the last mile only.

## 7. Standing cautions

- **Never let an agent import or sync products in AutoDS** (orders stall silently inside
  it without a variant-to-ASIN mapping).
- Amazon-as-supplier means branded retail goods in Amazon packaging reach the customer.
  RESEARCH.md already records that existing brand labels must not be represented as custom
  Celeste manufacture; nothing here changes that.
- Any script that touches the Celeste storefront must identify as `CelesteQAbot`. Amazon
  sweeps do not touch the storefront and are out of that rule's scope.
