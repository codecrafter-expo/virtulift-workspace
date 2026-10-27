# V5.0 — two offers, two suppliers, two six-colour lists

Read off both live Amazon listings on 2026-10-26, from each listing's own variation table
rather than its rendered swatches, which duplicate.

| | Buy 1 Get 1 Free | Buy 2 Get 2 Free |
|---|---|---|
| Supplier | **Leafigure** 2-Pack High Waist Leggings with Pockets | **CAMPSNAIL** 4 Pack Leggings |
| ASIN | `B0D6B1RTF4` | `B07XSL9HWL` |
| Pack | 2 pairs, $12.99 = **$6.50/pair** | 4 pairs, $19.79 = **$4.95/pair** |
| Rating | 4.3 / 9,835 | 4.4 / 30,917 |
| Pockets | **standard on every item** | an option — we must buy "Two Pockets" |
| Packs usable | **15** (11 Full Length, 4 on 7/8) | **5** |
| Colours shown | **6** | **5** |
| Celeste page | `…-v5-0-bogo` | `…-v5-0` |
| Bag | 2 lines, 1 free | 4 lines, 2 free |
| Shopper pays | $49.95 (was $99.90) | $99.90 (was $199.80) |

## The thing that decides everything

Neither supplier sells single pairs. Both sell **fixed packs**, and the "colour" option on
each listing is a whole pack — `Black/Navy Blue` is one Leafigure SKU,
`Black/Dark Grey/Navy/Army Green` is one CAMPSNAIL SKU. So neither page can let a shopper
pick freely: four free picks over six colours is 126 combinations against five CAMPSNAIL
can box, and two free picks is 36 against fifteen from Leafigure.

Both pages are therefore built the other way round: **the picks are constrained to packs
that exist**, and each order line is tagged with the pack and, where the size maps, the
exact ASIN to buy (`_sb_pack`, `_sb_pack_asin`).

## The colours

The two products carry **different six-colour lists**, because the two suppliers stock
different things. Four colours are common to both; each offer has what only its own
supplier sells. Showing just the selectable swatches is what makes this invisible to the
shopper — each page simply looks like a six-colour range.

| Celeste name | Leafigure (2-pack) | CAMPSNAIL (4-pack) | Hex | On Buy 1 Get 1 | On Buy 2 Get 2 |
|---|---|---|---|---|---|
| **Black** | Black | Black | `#000000` | yes | yes |
| **Carbon** | Grey | Dark Grey / Gray | `#3C4044` | yes | yes |
| **Midnight Navy** | Navy Blue | Navy | `#1B2A41` | yes | yes |
| **Army Olive** | Army Green | Army Green | `#4B5320` | yes | yes |
| **Hot Fudge** | Brown | — | `#4A332A` | yes | **no** |
| **Teal** | Teal | — | `#0B5664` | yes | **no** |
| **Evening Red** | — (no solid Red) | Wine / Wine Red | `#5E2129` | **no** | yes |

Buy 1 Get 1 shows six: Black, Carbon, Midnight Navy, Army Olive, Hot Fudge, Teal.
Buy 2 Get 2 shows five: Black, Carbon, Midnight Navy, Army Olive, Evening Red.

Left out entirely: White, Purple, Pink, Royal Blue (Leafigure), and Nude, Light Grey,
Grey Brown, Naked Sand, Turmeric, Sunshine Yellow, Light Purple (CAMPSNAIL, No-Pockets
only).

### Why Teal replaced Evening Red on the 2-pack, and only there

Ranked on what Leafigure can ship, a colour is strongest when it has a **solid** 2-pack —
that is what lets a shopper take two matching pairs rather than one pair plus a Black:

| Leafigure colour | Solid 2-pack | With Black |
|---|---|---|
| Black, Grey, Brown, Navy Blue, Army Green, **Teal** | yes | yes |
| Red | **no** | yes |
| White, Purple, Pink, Royal Blue | no | yes |

Red is the only one of the original six with no solid pack, so Evening Red could only ever
arrive beside Black. Swapping it for Teal gives the Buy 1 Get 1 page **six colours that
can each be had as a matching pair** — asserted in `test_gate.js`.

**Evening Red was kept on the 4-pack page**, because it is in 2 of the 5 CAMPSNAIL packs
(`3#black/Gray/Wine/Navy` and `Black/Navy/Army Green/Wine Red`). Dropping it from the
palette outright would have cut Buy 2 Get 2 from five packs to three. Since the two offers
are separate products, each keeps the colour its own supplier stocks.

The swap was made by renaming the option value on the BOGO product only
(`swap_colour.py`), which kept all 96 variants and their supplier mappings; adding a
seventh colour would have created 16 new variants.

### What colour Teal actually is — measured, not guessed

I sampled Leafigure's own Teal product photo
(`m.media-amazon.com/images/I/61BIyND4qcL`, 1028×1500) on a canvas, 55,213 garment pixels,
filtering to blue ≥ green > red at mid lightness to exclude the backdrop, the second black
pair, skin and shadow:

- **median `#034454`** — shadow-weighted, as a whole-garment median always is
- **upper quartile `#0B5664`** — a lit panel, which is what a swatch dot should match

`#0B5664` is the swatch value. This **corrects an assumption I made earlier**: I had
argued against Teal partly because "a bright teal sits outside the muted palette". Measured,
it is a deep petrol — darker than Carbon and about as saturated as Midnight Navy. It fits
the range comfortably, and that objection was wrong.

Teal needs a photo set; see `docs/GPT-IMAGE-PROMPT.md`.

## Buy 1 Get 1 Free — 15 packs

Leafigure sells its two cuts as different items with different colourways, so which sets
are live depends on the Length selected. `Regular` is the ankle-length cut; `Capri` is the
shorter one.

**Full Length → Leafigure Regular — 11 packs, all six colours**

| The two pairs | Supplier pack |
|---|---|
| Black + Black | `Black` |
| Carbon + Carbon | `Grey` |
| Midnight Navy + Midnight Navy | `Navy Blue` |
| Army Olive + Army Olive | `Army Green` |
| Hot Fudge + Hot Fudge | `Brown` |
| Teal + Teal | `Teal` |
| Black + Carbon | `Black/Grey` |
| Black + Midnight Navy | `Black/Navy Blue` |
| Black + Army Olive | `Black/Army Green` |
| Black + Hot Fudge | `Black/Brown` |
| Black + Teal | `Black/Teal` |

Every colour has a matching pair, and every colour can also be taken with Black.

**7/8 Length → Leafigure Capri — 4 packs, four colours**

| The two pairs | Supplier pack |
|---|---|
| Black + Black | `Black` |
| Black + Carbon | `Black/Grey` |
| Black + Midnight Navy | `Black/Navy Blue` |
| Black + Army Olive | `Black/Green` |

Every Capri pack contains Black, there are no matching pairs beyond Black, and **Teal and
Hot Fudge disappear** on 7/8. The picker re-derives this when Length changes.

Two caveats on this cut: Capri is normally mid-calf whereas Celeste calls the option
"7/8", so the mapping is the closest available rather than exact. And the Capri pack is
labelled `Black/Green`, not `Black/Army Green` — probably the same olive, but a different
label on the listing.

## Buy 2 Get 2 Free — 5 packs

CAMPSNAIL has no length dimension, so these apply to both Celeste lengths — itself worth
noting: the supplier has one garment length and the page sells two.

| The four pairs | Supplier pack |
|---|---|
| Black ×4 | `2#black` |
| Black, Black, Midnight Navy, Carbon | `Black/Black/Navy/Dark Grey` |
| Black, Carbon, Evening Red, Midnight Navy | `3#black/Gray/Wine/Navy` |
| Black, Carbon, Midnight Navy, Army Olive | `Black/Dark Grey/Navy/Army Green` |
| Black, Midnight Navy, Army Olive, Evening Red | `Black/Navy/Army Green/Wine Red` |

Every set contains Black, because every pack either supplier sells contains Black.

## How the picker behaves

Rail 1 is free. Picking on any rail keeps the rails before it and refills the ones after it
from whichever pack still fits, so the page is never sitting on a mix that cannot be
shipped and no rail is ever left empty. Colours that cannot start a pack from the current
state are **removed from the page**, not crossed out — on the rails, on the browse row
under the gallery, and in the theme's own swatch grid.

An exact-match rule on its own would deadlock: from all-black, changing one rail gives a
mix no pack contains, so every swatch would vanish. Choosing forwards and completing
behind the shopper is what avoids that.

`test_gate.js` runs the shipped gate function against all three configurations — b1g1f
Full, b1g1f 7/8, b2g2f — and asserts for each that no reachable state is unshippable, that
no rail is ever left with nothing shown, and that every pack listed can actually be
reached. 46 checks.

## Sizes — the same gap on both suppliers

Both sell paired sizes. Celeste sells eight.

| Celeste | Leafigure | CAMPSNAIL (Two Pockets) |
|---|---|---|
| XS | **nothing** | **nothing** |
| S, M | Small-Medium | Small-Medium |
| L, XL | Large-X-Large | Large-X-Large |
| 2XL | XX-Large | XX-Large |
| 3XL | **nothing** | 3X-Large — `2#black` only |
| 4XL | **nothing** | **nothing** |

So **XS and 4XL cannot be bought from either supplier**, and 3XL only in all-black on the
4-pack. Both pages still offer all eight sizes. The picker does not block them — that is a
commercial call, not a script's — but it tags such a line `_sb_pack_size: UNSUPPLIED` so it
cannot look fillable on the order.

The right fix is in the data, not the theme: set those variants unavailable, so the cart,
the checkout and every other surface agree.

## Economics

| | Buy 1 Get 1 | Buy 2 Get 2 |
|---|---|---|
| Shopper pays | $49.95 | $99.90 |
| Pack cost | $12.99 | $19.79 |
| Gross margin | **$36.96** | **$80.11** |
| Margin per pair delivered | $18.48 | $20.03 |

Before shipping, fees and returns. Buy 2 Get 2 is the better deal per pair delivered and
the bigger basket; Buy 1 Get 1 has the wider colour range, matching pairs in every colour,
and the lower entry price.

## Still open

**Both offers are now priced** — the two BXGY discounts were created on 2026-10-27 and
verified on a real cart ($49.95 for two pairs, $99.90 for four). See
[`DISCOUNTS.md`](DISCOUNTS.md). What remains is the recolour pass, the XS/4XL size gap
above, and a human look at the rendered pages.
