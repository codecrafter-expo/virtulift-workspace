# Buy 3 Get 3 Free — every colour combination, and which ones a supplier can actually fill

Prepared November 16, 2026 for the live V10 page
<https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0>
(Shopify product `8057659490355`, ACTIVE, template `square-hero-v10`, MAIN theme `146022301747`).

Analysis only. No theme file, product, discount, AutoDS route or supplier order was changed.

## Owner rules applied

Set by the owner on November 16:

- **Length:** 7/8 and Full Length both ship **Full Length**, whatever the customer selects. The
  sourcing record agrees independently — `bogo-15/EXPANDED-COSTS.md` notes no qualifying 7/8 pocket
  route was ever verified, and all 105 requested 7/8 cases remain unquoted.
- **Size:** 2XL→2XL, **3XL→3XL, 4XL→3XL**. XS is not covered by that rule; this analysis assumes
  **XS→S**, which still needs confirming.
- **Colour crosswalk:** navy→Carbon, gray→Volcanic Ash, burgundy/wine→Evening Red,
  army green→Grass Grey Green, brown→Hot Fudge. This is the crosswalk used throughout.

## The colour space

Six colours over six pair slots, each slot chosen independently, repeats allowed.

| Measure | Count |
|---|---:|
| Ordered slot selections (6⁶) | 46,656 |
| **Distinct colour sets — what actually has to be fulfilled** | **462** |

462 = C(11,6). Slot order changes nothing about what ships, so 462 is the real list. With the eight
Celeste sizes and length collapsed to Full, the mapping problem is **462 × 8 = 3,696 combinations**.

## Supplier building blocks

Verified across `pack-routing-20261110/`, `offer-leggings-only/` and `bogo-15/`, in Celeste labels:

| Block | Brand | Contents | Observed cost | Sizes available |
|---|---|---|---:|---|
| `six-1` | LZYVOO | 6 × Black | $41.39 | S, M, L, XL, 2XL, **3XL** |
| `six-2` | LZYVOO | 3 × Black + Volcanic Ash + Carbon + Hot Fudge | $41.39 | S, M, L, XL, 2XL, **3XL** |
| `six-3` | LZYVOO | 2 × Black + 2 × Volcanic Ash + 2 × Carbon | $41.39 | S, M, L, XL, 2XL, **3XL** |
| `six-4` | LZYVOO | Black + Volcanic Ash + Carbon + Evening Red + Grass Grey Green + Hot Fudge | $35.99 | S, M, L, XL, 2XL, **3XL** |
| `four-1..4` | CHRLEISURE | 4 × Black / BK+VA+CB+ER / BK+VA+CB+GG / BK+CB+HF+ER | $19.99–24.99 | S, M, L, XL, 2XL |
| `two-1..4` | Leafigure | BK+CB / 2 × BK / BK+VA / BK+GG | ~$13.99–14.99 | S-M, L-XL, 2XL |
| singles | SINOPHANT | Black, Volcanic Ash, Hot Fudge, Evening Red, Grass Grey Green | ~$7.99 ea | S-M, L-XL, 2XL; **3XL/4XL in Black only** |

Costs are the November 10–11 snapshot observations on file, not current quotes.

The LZYVOO six-pack family lists 16 colour mixes, but only **4** contain nothing outside Celeste's
palette — and those are exactly the presets already mapped. The other 12 carry cassis, camo, neon
pink, turquoise, teal, royal blue, rose, sky blue, mint, coral red or lilac, or split grey into
dark/light that one Volcanic Ash cannot express. **No single-pair Carbon/Navy source has ever been
verified** (`bogo-15/EXPANDED-COSTS.md`: "no matching single route has been verified").

## Routing result

Fewest supplier line items first, then fewest brands, then cost (`colour-routing-by-size.csv`):

| Size | Supplier size | Routable colour sets | One-pack |
|---|---|---:|---:|
| XS→S | Small / Small-Medium | 296 / 462 (64.1%) | 4 |
| S | Small / Small-Medium | 296 / 462 (64.1%) | 4 |
| M | Medium / Small-Medium | 296 / 462 (64.1%) | 4 |
| L | Large / Large-X-Large | 296 / 462 (64.1%) | 4 |
| XL | X-Large / Large-X-Large | 296 / 462 (64.1%) | 4 |
| 2XL | XX-Large | 296 / 462 (64.1%) | 4 |
| **3XL** | 3X-Large | **4 / 462 (0.9%)** | 4 |
| **4XL→3XL** | 3X-Large | **4 / 462 (0.9%)** | 4 |

**Overall: 1,784 of 3,696 combinations routable (48.3%). 1,912 have no supplier route (51.7%).**

Across S–2XL, item cost runs $33.98–$47.94 against $159.95 revenue, so cost is not the binding
constraint. Operational shape is: 187 of the 296 routable sets need **two brands in one customer
order**, and 90 need **six separate supplier line items**. Different brands mean different fabric,
shade and fit in one parcel — `pack-routing-20261110/research/four-six.md` warns about exactly this.

## Two separate blockers

**1. Carbon, at every size.** All 166 unroutable sets at S–2XL contain Carbon.

| | Colour sets | Routable at S–2XL |
|---|---:|---:|
| No Carbon | 210 | **210 (100%)** |
| Contains Carbon | 252 | 86 (34%) |

Carbon only enters an order inside a fixed pack mix or paired 1:1 with Black via `two-1`, so most
Carbon quantities cannot be hit. Dropping Carbon from the picker leaves C(9,5) = **210 sets, 100%
routable** with no new sourcing. Alternatively, **sourcing one navy single takes S–2XL coverage to
462/462**; modelled at the ENERBLOOM $14.99 lead, median item cost becomes $47.94 and the worst
case $89.94 for six Carbon against $159.95 revenue.

**2. The 3XL/4XL cliff — new, and caused by the updated size rule.** At 3X-Large only the LZYVOO
six-packs exist. No CHRLEISURE 4-pack, no Leafigure 2-pack, and singles only in Black. Nothing can
be composed, so **only the 4 preset mixes are fillable at 3XL and 4XL**.

This is a direct trade against the earlier rule:

| 3XL/4XL rule | Colour sets fillable per size | Fit |
|---|---:|---|
| →3XL (current) | 4 | true size |
| →2XL (original) | 296 | one size small |

Mapping 4XL down to 2XL buys 292 more colour sets per size at the cost of fit. Mapping to 3XL
preserves fit and accepts a preset-only offer for those two sizes. Worth noting that a genuine
**4X-Large exists in Black** in the SINOPHANT singles catalogue, so an all-Black 4XL could be
filled at true size if that were wanted.

## Walifrey single-variant route (owner request, November 16)

Owner asked to map everything from Walifrey singles, `B0CBS1RSBD`. That family was already audited
on October 12 and is recorded in `../../variant-matrix-2026-10-12.json` as `L2`, so no fresh Amazon
read was needed. **13 colours: Black, Blue, Brown, Green, Grey, Khaki, Neon Yellow, Purple, Red,
White, Light Blue, Neon Green, Pink — and five grouped size bands.**

Crosswalk onto Celeste, with the October 12 prices:

| Celeste | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large |
|---|---|---:|---:|---:|---:|
| Black | Black | $7.99 | $7.99 | $8.99 | $9.99 |
| Volcanic Ash | Grey | $9.99 | $9.99 | $9.99 | $9.99 |
| Hot Fudge | Brown | $7.99 | $8.99 | $9.99 | — |
| Evening Red | Red | $9.99 | $9.99 | $9.99 | — |
| Grass Grey Green | Khaki *or* Green | $9.99 | $9.99 | $9.99 | — |
| **Carbon** | **nothing — no navy in the family** | — | — | — | — |

**Walifrey does not solve Carbon.** It has Blue and Light Blue, neither of which is navy, and Carbon
is `#243640`. So the Carbon blocker survives the switch to singles.

| Celeste size | Walifrey band | Colour sets fillable |
|---|---|---:|
| XS→S, S, M | Small-Medium | 210 / 462 (45.5%) |
| L, XL | Large-X-Large | 210 / 462 (45.5%) |
| 2XL | XX-Large | 210 / 462 (45.5%) |
| **3XL** | 3X-Large | **7 / 462** |
| **4XL→3XL** | 3X-Large | **7 / 462** |

**Walifrey singles alone: 1,274 of 3,696 (34.5%)** — lower than the 1,784 (48.3%) the mixed
pack route reaches, because the packs at least contain navy. Missing-colour counts across the 2,422
unroutable rows: Carbon 2,016, and Hot Fudge / Evening Red / Grass Grey Green 504 each, all from the
3X-Large band where only Black and Grey exist.

Item cost $47.94–$59.94 against $159.95 revenue, versus $33.98–$47.94 on the pack route. So singles
cost roughly $10 more per order and need six line items, but come from **one brand with uniform
fabric**, which the multi-pack composition cannot offer.

**Drop Carbon and this route becomes clean: 210 of 210 colour sets at XS–2XL, 100%.** 3XL and 4XL
stay restricted to Black and Grey whatever else is decided.

Two things still have to be resolved before this can be wired up:

1. **13 of the 17 colour × size child ASINs are unknown.** The October 12 audit recorded one ASIN
   per size row, and each row's base price equals its Black column exactly, so those four are the
   Black children. Every other colour × size child must be read off the listing — the November 10
   handoff rule applies: never use a representative parent as the Buy ID. Worksheet:
   `walifrey-child-asin-worksheet.csv`.
2. **Two shade calls.** Grass Grey Green maps to Khaki or Green, unresolved; and Evening Red maps to
   plain "Red", not burgundy, the same mismatch `bogo-15/REPORT.md` already flagged.

The October 12 audit carried status `HOLD_EXACT_OFFER_AND_DELIVERY` with delivery unquoted, and
`candidates.csv` records it `NOT_APPROVED`. Prices above are displayed swatch prices, not verified
purchase quotes.

## Files

- `walifrey-singles-mapping.csv` — 3,696 rows: every colour set × size on the Walifrey route, with
  the per-colour line list, line-item count, item cost, and which colours are missing when not fillable.
- `walifrey-child-asin-worksheet.csv` — the 17 colour × size cells, 4 filled, 13 to confirm.
- `colour-routing-by-size.csv` — **the mapping table.** 3,696 rows: colour set × size, with route,
  block list, supplier line items, brands mixed, item cost and `Routable` yes/no.
- `colour-routing-462.csv` — colour-only view at S–2XL block availability.
- `colour-combinations-462.csv` — the 462 sets against exact packs only, with nearest pack and
  wrong-garment count if substituted. 454 of 462 would ship at least one wrong colour and 204 three
  or more, so nearest-pack substitution is not a quiet fallback.
- `full-selection-space-7392.csv` — the original colour × length × size enumeration, kept as the
  record of the raw space before the owner's size/length rules.
- `build_colour_routing_by_size.py`, `build_colour_routing.py`, `build_combination_space.py` — generators.

## Status

The staged fixed-pack route in `../pack-routing-20261110/` is still **not installed** and AutoDS is
still **not connected**, so the live page continues to create separate garment lines and accepts all
462 colour sets at all eight sizes, including the 1,912 combinations with no supplier route. Nothing
here authorises a publish, a supplier order or an AutoDS change.
