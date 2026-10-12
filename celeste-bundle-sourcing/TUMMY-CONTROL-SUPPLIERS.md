# Full-length tummy-control legging suppliers under $9.99 — 12 October 2026

Live Keepa data. 90-day time-weighted average of the NEW offer, in-stock listings only, so
clearance spikes are excluded by construction. Kidswear and non-full-length (capri, crop,
7/8, biker) filtered out. **315 listings matched; 229 qualified; 16 suppliers.**

## Correction first

[LEGGING-SUPPLIER-VERDICT.md](LEGGING-SUPPLIER-VERDICT.md) reported "zero women's single
leggings under $10.49". **That was wrong, caused by a defect in my own query.**

Keepa's `outOfStockPercentage90_lte` filters on the **AMAZON** offer, not the NEW offer.
Nearly every third-party legging shows Amazon-out-of-stock at 100%, because Amazon itself
never stocks it. The filter therefore deleted almost the entire result set:

| Query at <= $9.99 | Matches |
|---|---:|
| no stock filter | 16,300 |
| `outOfStockPercentage90_lte=20` (what was used) | **1** |
| `outOfStockPercentage90_NEW_lte=20` (correct) | **16,100** |

Corrected counts for women's single leggings at a durable price:

| Ceiling | Was reported | Actual |
|---|---:|---:|
| <= $4.50 (85% B3G2F) | 0 | **20** |
| <= $5.00 (85% B2G1F) | 0 | **88** |
| <= $5.99 (80%) | 0 | **223** |
| <= $7.49 (75%) | 0 | **1,139** |
| <= $9.99 | — | **16,200** |
| packs <= $26.97 | 8 | **3,098** |

The scripts are fixed and a regression test pins the field name. The margin arithmetic in
that document stands; its market-depth conclusion does not.

## Recommendation: BLUEENJOY

**Parent `B0HB46GPLZ` — "BLUEENJOY Leggings for Women, High Waisted Full Length Tummy
Control Buttery Soft Yoga Pants"**

| | |
|---|---|
| Variations | 75 |
| Colours | 15 (14 qualify under $8.10) |
| Size labels | Small-Medium, Large-X-Large, XX-Large |
| Sizes covered | **S, M, L, XL** |
| Per-unit price | **$6.91 – $8.10** |
| Worst-case margin | **75.7% B2G1F / 73.0% B3G2F** |

It wins on **price consistency**, which is what actually governs margin when every variant
must clear the bar. At a $8.10 ceiling it keeps **14 colours, and all 14 are available in
both size blocks** — so the full S–XL ladder is purchasable in every one of those colours.

## The full shortlist

| Supplier | Parent | Vars | Colours | Sizes covered | $/unit | Worst-case B3G2F |
|---|---|---:|---:|---|---|---:|
| **BLUEENJOY** | `B0HB46GPLZ` | 75 | 15 | S M L XL | $6.91–8.10 | **73.0%** |
| **FULLSOFT** | `B0DR7CXT6Q` | 97 | **38** | S M L XL | $6.45–9.99 | 66.7% |
| Bluemaple | `B0GYNMSC14` | 27 | 9 | S M L XL | $7.98–9.27 | 69.1% |
| Aymnlox | `B0FP2GQ6VT` | 12 | 10 | S M only | $8.14–9.35 | 68.8% |
| SINOPHANT | `B0CLVF2VB6` | 36 | 11 | 2X 3X 4X only | $9.35–9.90 | 67.0% |
| ~~Generic~~ | `B0GFFH3JLR` | 52 | 14 | S M L XL | $9.97–9.99 | 66.7% |

- **FULLSOFT** has the broadest palette — 38 colours, 97 variations, and the single
  cheapest ASIN in the whole set (`B08K987KMM`, black, Large-X-Large, **$6.45**). It is
  already a vetted seed from the Sep 24 benchmark. But its prices run right up to $9.99,
  and the worst case is what sets the margin.
- **SINOPHANT** is a plus-size line only (2X–4X). Irrelevant to this product, but it is a
  candidate for the separate **UltraSculpt Plus** product (1X–4X at $34.95).
- **"Generic"** is excluded on fitness for purpose: the listings are *"Womens Christmas
  Leggings Cute Xmas Tree Print Soft Pajama Pants"* — novelty sleepwear, not tummy-control
  activewear, despite matching the keywords.

## Colours surviving each price ceiling

The actionable table. Buying only below a ceiling is how the worst-case margin is held.

| Ceiling | B3G2F margin | FULLSOFT | BLUEENJOY | Bluemaple | Aymnlox | all suppliers |
|---|---:|---:|---:|---:|---:|---:|
| <= $7.00 | 76.6% | 1 | 1 | 0 | 0 | 3 |
| <= $7.50 | 75.0% | 1 | 6 | 0 | 0 | 8 |
| <= $8.00 | 73.3% | 1 | **14** | 2 | 0 | 21 |
| **<= $8.10** | **73.0%** | 1 | **14** | 3 | 0 | **22** |
| <= $8.50 | 71.6% | 2 | 14 | 8 | 2 | 32 |
| <= $9.00 | 70.0% | 3 | 14 | 8 | 2 | 40 |
| <= $9.99 | 66.7% | **20** | 14 | 9 | 10 | **96** |

Two defensible operating points:

- **BLUEENJOY at <= $8.10** — 14 colours, full S–XL in every one, **73.0%** guaranteed.
- **BLUEENJOY + FULLSOFT at <= $9.99** — 34 colours between them, **66.7%** floor. Use
  FULLSOFT only for colours BLUEENJOY lacks, and accept the lower floor on those SKUs.

## Two things to know before buying

**1. Nobody sells XS.** Every supplier in this band uses **grouped sizing** — "Small-Medium"
and "Large-X-Large" — so two purchase SKUs cover four sizes (S, M, L, XL). Not one of the
16 suppliers offers XS at any price under $9.99. The Shopify pack product currently sells
XS across all 27 colours, so **XS orders cannot be fulfilled from this supply** and need
either a separate source or removal from the size selector.

**2. 85% is still not reachable here.** 85% needs <= $5.00/unit (B2G1F) or <= $4.50 (B3G2F).
The best full-range option above is $8.10, giving 73%. The corrected counts do show 20
single listings under $4.50 and 88 under $5.00, so an 85% search is now worth running
properly — but those are individual ASINs, not a 10-colour XS–XL ladder, and they were not
filtered for full-length tummy control. That is a separate run.

## Method

Pipeline in [`keepa/`](keepa/); `offers.py` holds the margin maths, pack parsing and size
normalisation (70 tests, no API key needed). Evidence: [`keepa/tummy_control.csv`](keepa/tummy_control.csv).

A second defect was found and fixed during this run: `normalise_sizes` split labels on
hyphens, so **"Large-X-Large" parsed as "LARGE", "X", "LARGE" and recorded only L** —
silently dropping XL from every grouped listing and understating size coverage across the
board. It now scans for size tokens longest-first, and plus-size labels are consumed so
"XX-Large" cannot leak through as an XL. Both suppliers' XL coverage above comes from that
fix.

Read-only throughout. No Shopify, cart, order, theme or AutoDS state was touched, and no
request was made to the Celeste storefront.
