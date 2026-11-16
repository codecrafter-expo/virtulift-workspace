# Buy 3 Get 3 Free — the complete customer selection space, and what the supplier can actually fill

Prepared November 16, 2026, for the live V10 page
<https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0>
(Shopify product `8057659490355`, ACTIVE, template `square-hero-v10`, MAIN theme `146022301747`).

This folder answers one question only: **how many colour combinations can a customer select at
the Buy 3 Get 3 Free tier, and how many of those can be bought as a single supplier pack?**
It changes no theme file, product, discount or AutoDS route.

## What the customer can select

Read from the live product's own option set and from `v10-shopify/src/clx-v10-presets.js`:

| Control | Values | Count |
|---|---|---:|
| Colour, per pair slot | Black, Hot Fudge, Volcanic Ash, Carbon, Evening Red, Grass Grey Green | 6 |
| Pair slots at B3G3F | 3 paid + 3 free, each slot chosen independently, repeats allowed | 6 |
| Length | 7/8 Length, Full Length — **shared across all six pairs** | 2 |
| Size | XS, S, M, L, XL, 2XL, 3XL, 4XL — **shared across all six pairs** | 8 |

| Measure | Value |
|---|---:|
| Ordered slot selections (what the UI distinguishes) | 6<sup>6</sup> = **46,656** |
| Distinct colour **sets** (slot order is irrelevant to fulfilment) | C(11,6) = **462** |
| Length × Size | **16** |
| **Fulfilment-distinct combinations** | 462 × 16 = **7,392** |
| Ordered selections including length and size | **746,496** |

The four `Select Bundle` presets (All Black, Dark Mix, Core Mix, All Colours) are shortcuts into
this same space, not a restriction on it. `clx-v10-presets.js` keeps custom choices and reports
`Custom colours selected`, so all 462 colour sets are reachable today.

## What the supplier can fill

Your link `B0DHG8KP5L` is a child of the **LZYVOO 6-pack** family — the same family the
November 10 mapping already uses. Recorded in
`../pack-routing-20261110/research/four-six-current-evidence.json`:

- **16** colour mixes offered, × **6** sizes (Small, Medium, Large, X-Large, XX-Large, 3X-Large)
- **no length option at all**

Only **4 of the 16** mixes contain nothing outside Celeste's palette, and they are exactly the
four presets already mapped in `../pack-routing-20261110/SIZE-SPECIFIC-MAPPING.csv`:

| Preset | Celeste colours | Literal supplier mix |
|---|---|---|
| `six-1` All Black | 6 × Black | Black,black,black,black,black,black |
| `six-2` Dark Mix | 3 × Black + Volcanic Ash + Carbon + Hot Fudge | Black,black,black,gray,navy,brown |
| `six-3` Core Mix | 2 × Black + 2 × Volcanic Ash + 2 × Carbon | Black,black,gray,gray,navy,navy |
| `six-4` All Colours | Black + Volcanic Ash + Carbon + Evening Red + Grass Grey Green + Hot Fudge | Black,gray,navy,burgundy,army Green,brown |

The other 12 mixes each contain a colour Celeste does not sell — cassis, camo green/gray, neon
pink, turquoise, teal, royal blue, rose, sky blue, mint, coral red, grass green, lilac pink, red —
or split grey into dark/light, which Celeste's single Volcanic Ash cannot express.

**`B0DHG8KP5L` is mix `Black,black,navy,brown,army Green,cassis`, size X-Large.** Cassis is not a
Celeste colour, so this specific child is not usable as a pack for any store combination. The
All Colours six-pack at X-Large is **`B0DHGBBJSZ`**. The same trap is recorded in the
November 10 README for `B0F1D3NGD9`.

**Purchasable combinations: 4 mixes × 6 sizes = 24.**

## The gap

| | Count | Share |
|---|---:|---:|
| Fulfilment-distinct combinations a customer can select | 7,392 | 100% |
| Exactly buyable as one supplier pack | **48** | **0.65%** |
| Colour set has no exact supplier pack | 5,496 | 74.4% |
| Size has no supplier six-pack at all (XS, 4XL) | 1,848 | 25.0% |

Of the 462 colour sets, **4 are exactly buyable**. The 48 figure is 4 sets × 6 supplier sizes × 2
Celeste lengths, because both lengths resolve to the same length-less supplier item — so the
storefront's Length control cannot be honoured on this path and is cosmetic for pack fulfilment.

Substituting an off-preset order to its nearest pack is not a quiet fix. Across the 462 colour
sets, the number of garments that would arrive the **wrong colour**:

| Wrong garments | Colour sets |
|---:|---:|
| 0 | 4 |
| 1 | 64 |
| 2 | 190 |
| 3 | 149 |
| 4 | 52 |
| 5 | 3 |

454 of 462 colour sets would ship at least one wrong-colour garment; 204 would ship three or more.

## Files

- `colour-combinations-462.csv` — every colour set, its literal supplier colours, exact pack if
  one exists, nearest pack, and wrong-garment count if substituted.
- `full-selection-space-7392.csv` — the same sets × Length × Size, with the exact child ASIN in
  `BuyID` for the 48 buyable rows and a `Status` of `EXACT`, `NO_EXACT_SUPPLIER_PACK` or
  `NO_SUPPLIER_SIZE`.

Regenerate with the script recorded in this commit message's analysis; inputs are the live product
option set and `../pack-routing-20261110/`.

## Status

Analysis only. The staged fixed-pack route in `../pack-routing-20261110/` is still **not
installed** and AutoDS is still **not connected**, so the live page continues to create separate
garment lines. Nothing here authorises a publish, a supplier order or an AutoDS change.
