# Buy 3 Get 3 Free — every colour combination, mapped to Walifrey singles

Prepared November 16, 2026 for the live V10 page
<https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0>
(Shopify product `8057659490355`, ACTIVE, template `square-hero-v10`, MAIN theme `146022301747`).

Analysis only. No theme file, product, discount, AutoDS route or supplier order was changed.

## Decisions applied (all owner, November 16)

- **Length:** 7/8 and Full Length both ship **Full Length**. The sourcing record agrees — no
  qualifying 7/8 pocket route was ever verified (`bogo-15/EXPANDED-COSTS.md`).
- **Size:** 2XL→2XL, 3XL→3XL. **4XL now maps to Walifrey's real 4X-Large band** rather than down to
  3XL, because that band exists and carries the same two colours at the same $9.99 — true size at
  no cost. This supersedes the earlier 4XL→3XL instruction; coverage is identical either way.
  **XS→Small-Medium** is assumed, since Walifrey has no XS. Still unconfirmed.
- **Supplier:** Walifrey singles, `B0CBS1RSBD` family, one brand for every garment.
- **Colour crosswalk, final:**

| Celeste | Walifrey | Note |
|---|---|---|
| Black | Black | |
| Volcanic Ash | Grey | |
| Hot Fudge | Brown | |
| Evening Red | Red | plain Red, not burgundy — shade differs from the store swatch |
| Grass Grey Green | **Green** | owner choice over Khaki |
| Carbon | **Blue** | owner choice. Carbon is `#243640`, a dark slate-navy; Walifrey Blue is a brighter blue. **This is the largest visible shade stretch in the mapping.** |

## The colour space

Six colours over six pair slots, chosen independently, repeats allowed. Ordered picks are 6⁶ =
46,656, but slot order does not change what ships, so the real list is **462 distinct colour sets**
(C(11,6)). With eight sizes and length collapsed to Full, the mapping problem is **462 × 8 = 3,696**.

## Walifrey catalogue

13 colours — Black, Blue, Brown, Green, Grey, Khaki, Neon Yellow, Purple, Red, White, Light Blue,
Neon Green, Pink — across five grouped size bands. Audited October 12, 2026 and recorded in
`../../variant-matrix-2026-10-12.json` as `L2`, so no fresh Amazon read was required.

| Celeste colour | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---:|---:|---:|---:|---:|
| Black | Black | $7.99 | $7.99 | $8.99 | $9.99 | $9.99 |
| Volcanic Ash | Grey | $9.99 | $9.99 | $9.99 | $9.99 | $9.99 |
| Hot Fudge | Brown | $7.99 | $8.99 | $9.99 | — | — |
| Evening Red | Red | $9.99 | $9.99 | $9.99 | — | — |
| Grass Grey Green | Green | $9.99 | $9.99 | $9.99 | — | — |
| Carbon | Blue | $9.99 | $9.99 | $9.99 | — | — |

**Above XX-Large, Walifrey stocks only Black and Grey.**

## Result

| Celeste size | Walifrey band | Colour sets fillable | Colours |
|---|---|---:|---:|
| XS→S | Small-Medium | **462 / 462 (100%)** | 6 |
| S | Small-Medium | **462 / 462 (100%)** | 6 |
| M | Small-Medium | **462 / 462 (100%)** | 6 |
| L | Large-X-Large | **462 / 462 (100%)** | 6 |
| XL | Large-X-Large | **462 / 462 (100%)** | 6 |
| 2XL | XX-Large | **462 / 462 (100%)** | 6 |
| 3XL | 3X-Large | 7 / 462 | 2 |
| 4XL | 4X-Large | 7 / 462 | 2 |

**2,786 of 3,696 combinations fillable (75.4%).** Every one of the 910 that are not is 3XL or 4XL
asking for a colour Walifrey does not stock above XX-Large — Hot Fudge, Carbon, Evening Red and
Grass Grey Green, 504 rows each.

**XS through 2XL is completely solved.** Any of the 462 colour sets, one brand, uniform fabric,
1–6 line items per order.

Item cost $47.94–$59.94 against $159.95 revenue — 63% gross margin even in the worst case. Line
items per order: 1 (40 combinations), 2 (460), 3 (1,200), 4 (900), 5 (180), 6 (6).

## What is left

**3XL and 4XL.** No source in the repo covers them beyond Black and Grey. The one partial
improvement available: the LZYVOO six-packs exist at 3X-Large in four mixes, so falling back to
those presets at 3XL would lift it from 7 to 10 of 462 sets (All Black overlaps). Nothing covers
4XL beyond Black and Grey — LZYVOO has no 4XL at all. The practical options are to restrict the
colour picker to Black and Grey at these two sizes, or offer the four presets at 3XL.

**21 of the 22 colour × size child ASINs.** The October audit recorded one ASIN per size band, not
per colour. `candidates.csv` documents Small-Medium `B0CBS1RSBD` as the Black child; the other four
size-level captures have an unconfirmed colour child, and at 3X/4X-Large the Black and Grey prices
are identical so price cannot disambiguate them. Every cell must be read off the listing before
AutoDS wiring — the November 10 rule stands: never use a representative parent as the Buy ID.
Worksheet: `walifrey-child-asin-worksheet.csv`.

**Two shade confirmations.** Carbon→Blue and Evening Red→Red are both approximations the customer
will see. Worth a visual check against the live PDP swatches before launch.

**Commercial status.** The October 12 audit carries `HOLD_EXACT_OFFER_AND_DELIVERY` with delivery
unquoted, and `candidates.csv` records the family `NOT_APPROVED`. Prices here are displayed swatch
prices from that audit, not verified purchase quotes, and six singles will not necessarily ship as
one parcel.

## Files

- `walifrey-singles-mapping.csv` — **the mapping table.** 3,696 rows: colour set × size, with the
  Walifrey order, line-item count, item cost, and missing colours where not fillable.
- `walifrey-child-asin-worksheet.csv` — the 22 colour × size cells to confirm.
- `colour-routing-by-size.csv` — the earlier multi-brand pack/single routing (1,784 of 3,696), kept
  for comparison.
- `colour-routing-462.csv`, `colour-combinations-462.csv`, `full-selection-space-7392.csv` — earlier
  enumerations against pack-only and nearest-pack substitution.
- `build_walifrey_mapping.py` and the other `build_*.py` — generators.

## Status

The staged fixed-pack route in `../pack-routing-20261110/` is still **not installed** and AutoDS is
still **not connected**, so the live page continues to create separate garment lines and accepts all
462 colour sets at all eight sizes, including the 910 combinations with no Walifrey route. Nothing
here authorises a publish, a supplier order or an AutoDS change.
