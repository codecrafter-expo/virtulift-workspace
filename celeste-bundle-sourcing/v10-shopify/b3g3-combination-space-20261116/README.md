# Buy 3 Get 3 Free — all 3,696 combinations mapped to Walifrey singles

Prepared November 16, 2026 for the live V10 page
<https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0>
(Shopify product `8057659490355`, ACTIVE, template `square-hero-v10`, MAIN theme `146022301747`).

Analysis only. No theme file, product, discount, AutoDS route or supplier order was changed.

## The space

Six colours over six pair slots, chosen independently, repeats allowed. Ordered picks are 6⁶ =
46,656, but slot order does not change what ships, so the real list is **462 distinct colour sets**
(C(11,6)). Across eight Celeste sizes, with length collapsed, that is **462 × 8 = 3,696
combinations** to map. **All 3,696 now have a route.**

## Rules applied (all owner, November 16)

**Length** — 7/8 and Full Length both ship **Full Length**. The sourcing record agrees: no
qualifying 7/8 pocket route was ever verified (`bogo-15/EXPANDED-COSTS.md`).

**Colour crosswalk**

| Celeste | Walifrey | Note |
|---|---|---|
| Black | Black | |
| Volcanic Ash | Grey | |
| Hot Fudge | Brown | |
| Evening Red | Red | plain Red, not burgundy |
| Grass Grey Green | Green | owner choice over Khaki |
| Carbon | Blue | owner choice. Carbon is `#243640`, a dark slate-navy; Walifrey Blue is brighter. **Largest visible shade stretch in the mapping.** |

**Size — per-colour fallback cascade.** 3XL falls to 3X-Large if that colour has it, else XX-Large.
4XL falls to 4X-Large if available, else 3X-Large, else XX-Large. XS→Small-Medium is assumed, since
Walifrey has no XS; still unconfirmed.

| Celeste colour | Walifrey | 3XL ships as | 4XL ships as |
|---|---|---|---|
| Black | Black | 3X-Large | 4X-Large |
| Volcanic Ash | Grey | 3X-Large | 4X-Large |
| Hot Fudge | Brown | **XX-Large** | **XX-Large** |
| Carbon | Blue | **XX-Large** | **XX-Large** |
| Evening Red | Red | **XX-Large** | **XX-Large** |
| Grass Grey Green | Green | **XX-Large** | **XX-Large** |

## Walifrey catalogue

13 colours across five grouped size bands, audited October 12, 2026 and recorded in
`../../variant-matrix-2026-10-12.json` as `L2`. No fresh Amazon read was required.

| Celeste colour | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---:|---:|---:|---:|---:|
| Black | Black | $7.99 | $7.99 | $8.99 | $9.99 | $9.99 |
| Volcanic Ash | Grey | $9.99 | $9.99 | $9.99 | $9.99 | $9.99 |
| Hot Fudge | Brown | $7.99 | $8.99 | $9.99 | — | — |
| Evening Red | Red | $9.99 | $9.99 | $9.99 | — | — |
| Grass Grey Green | Green | $9.99 | $9.99 | $9.99 | — | — |
| Carbon | Blue | $9.99 | $9.99 | $9.99 | — | — |

## Result — 100% coverage

| Celeste size | Nominal band | Fillable | At true size | Two size bands in one parcel |
|---|---|---:|---:|---:|
| XS→S | Small-Medium | 462 / 462 | 462 | 0 |
| S | Small-Medium | 462 / 462 | 462 | 0 |
| M | Small-Medium | 462 / 462 | 462 | 0 |
| L | Large-X-Large | 462 / 462 | 462 | 0 |
| XL | Large-X-Large | 462 / 462 | 462 | 0 |
| 2XL | XX-Large | 462 / 462 | 462 | 0 |
| 3XL | 3X-Large | 462 / 462 | **7** | **371** |
| 4XL | 4X-Large | 462 / 462 | **7** | **371** |

Item cost $47.94–$59.94 against $159.95 revenue — **63% gross margin at worst**. One brand, uniform
fabric, 1–6 line items per order.

**XS through 2XL is clean:** every colour set, every garment at the nominal band, no compromise.

## What the cascade costs at 3XL and 4XL

The rule buys full coverage by shipping some garments smaller than ordered, so the exposure sits
entirely in the top two sizes:

- **7 of 462** combinations ship at true size — the Black/Grey-only sets.
- **84 of 462** use only fallback colours, so the whole parcel arrives at XX-Large.
- **371 of 462** mix Black/Grey with a fallback colour, so **one parcel contains two different
  physical sizes**.
- **742 combinations in total** (20.1% of all 3,696) ship two size bands in one order.
- **455 combinations** include a garment **two bands undersized** — every 4XL order containing any
  of Brown, Blue, Red or Green, which ships those pairs at XX-Large.

That last line is the one to weigh. Walifrey's bands are grouped, so XX-Large against a nominal
4X-Large is roughly two size steps: a 4XL customer receives 2XL leggings for part of the order.
Expect returns on those, and consider restricting 3XL/4XL to Black and Grey, or labelling the other
colours as unavailable at those sizes rather than silently substituting.

## Before this can be wired up

**~~21 of the 22 colour × size child ASINs~~ — RESOLVED November 16.** All 22 cells now carry a real
child ASIN, so every routable row in `walifrey-singles-mapping.csv` has a complete `BuyIds` list.

| Celeste colour | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---|---|---|---|---|
| Black | Black | `B0CBS1RSBD` | `B0CBS423LL` | `B0CBS17C2D` | `B0FVSMZC4W` | `B0FVSLB3MT` |
| Volcanic Ash | Grey | `B0CBS6N1SF` | `B0CBS1WKKB` | `B0CBS4LKXJ` | `B0FVSL1XNQ` | `B0FVSK4JJW` |
| Hot Fudge | Brown | `B0D97R33WW` | `B0D97Q17WR` | `B0D97RL3FM` | — | — |
| Evening Red | Red | `B0D97Z5ZT4` | `B0D97Z21S9` | `B0D97ZP6T9` | — | — |
| Grass Grey Green | Green | `B0D97RX9YZ` | `B0D97PM81C` | `B0D97Q34M6` | — | — |
| Carbon | Blue | `B0CBT8GD3M` | `B0CBT8V717` | `B0CBT9R4FM` | — | — |

All are **Fit Type: Full Length** children. Capri children exist in the family and are deliberately
excluded; Capri must never be substituted for 7/8.

Source: `walifrey-capture/scrunch-walifrey-live-options-oct09.json`, an existing capture of the
Walifrey variation family found at `Desktop/celeste-fulfillment-queue/supplier-review-2026-10-08/`.
It holds 59 children, 41 Full Length, each labelled with fit, size and colour. **No Amazon request
was made** — Amazon refuses automated access to its product pages (the built-in browser is served
"Access restricted / Continued access by an unauthorized AI agent" and WebFetch returns 503), and
the only way past that interstitial is its bot gate.

The capture also confirms the inference drawn earlier from the price matrix: because each size row's
base price equalled its Black column, the five size-level ASINs recorded in October had to be the
Black children — and the capture labels all five exactly that way.

Dated **October 9, 2026** for the ASINs and **October 12** for prices. ASINs are stable identifiers,
but price, availability and delivery may have moved; re-check before relying on cost.

`extract_amazon_children.py` remains here for the next family. It reads the twister payload
(`dimensionValuesDisplayData` / `asinVariationValues`) out of a page saved from a browser as
"Webpage, HTML only" and fetches nothing. Verified against the saved Leafigure page in this repo:
63 child ASINs with colour, size and fit.

**Two shade confirmations.** Carbon→Blue and Evening Red→Red are approximations the customer will
see. Worth a visual check against the live PDP swatches before launch.

**Commercial status.** The October 12 audit carries `HOLD_EXACT_OFFER_AND_DELIVERY` with delivery
unquoted, and `candidates.csv` records the family `NOT_APPROVED`. Prices here are displayed swatch
prices from that audit, not verified purchase quotes, and six singles will not necessarily ship as
one parcel.

## Files

- `walifrey-singles-mapping.csv` — **the mapping table.** 3,696 rows: colour set × size, with the
  per-colour Walifrey order and band, bands in parcel, mixed-size flag, max size steps down,
  line-item count and item cost.
- `walifrey-child-asin-worksheet.csv` — the 22 colour × size cells to confirm.
- `colour-routing-by-size.csv` — the earlier multi-brand pack/single routing (1,784 of 3,696), kept
  for comparison.
- `colour-routing-462.csv`, `colour-combinations-462.csv`, `full-selection-space-7392.csv` — earlier
  enumerations against pack-only and nearest-pack substitution.
- `build_walifrey_mapping.py` and the other `build_*.py` — generators.

## Status

The staged fixed-pack route in `../pack-routing-20261110/` is still **not installed** and AutoDS is
still **not connected**, so the live page continues to create separate garment lines and none of
this mapping is in effect. Nothing here authorises a publish, a supplier order or an AutoDS change.
