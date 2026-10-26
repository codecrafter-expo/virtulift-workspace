# UltraSculpt V5.0 — supplier colour map and the combinations the page allows

Read off the live Amazon listing on 2026-10-26. Everything below comes from the listing's
own variation table (66 ASINs), not from the rendered swatches, which duplicate.

- **Supplier:** CAMPSNAIL 4 Pack Leggings, ASIN **B07XSL9HWL**
- **Price:** $19.79 per 4-pack = **$4.95 a pair** (typical price $21.99)
- **Rating:** 4.4 from 30,917 reviews

## The thing that decides everything

The supplier does not sell single pairs. It sells **fixed four-colour packs**, and the
"colour" option on the listing is a whole pack: `Black/Dark Grey/Navy/Army Green` is one
SKU. There are three dimensions — **Pockets** (No / Two), **Size** (paired, see below) and
**Pack** (14 of them).

That is why the V5 page cannot let a shopper pick any four colours they like. Four free
picks across six colours is 126 combinations; the supplier sells 14, and on the line we
need, six. Anything else means buying two packs and eating the remainder.

So the page is built the other way round: **the four picks are constrained to packs that
actually exist**, and each order line is tagged with the pack to buy (`_sb_pack`).

## Pockets: the line we have to buy from

The Celeste PDP sells side pockets — it is in `pdp_feature_tags` ("Side Pockets"), in the
benefit blocks, and in the source slug. So V5 has to come from the supplier's **Two
Pockets** line. That line is much narrower than the listing looks:

| Pack | Sizes available (Two Pockets) | On brand? |
|---|---|---|
| `2#black` (4× black) | S-M, L-XL, XX-L, 3X-L | yes |
| `Black/Black/Navy/Dark Grey` | S-M, L-XL, XX-L | yes |
| `3#black/Gray/Wine/Navy` | S-M, L-XL, XX-L | yes |
| `Black/Dark Grey/Navy/Army Green` | S-M, L-XL, XX-L | yes |
| `Black/Navy/Army Green/Wine Red` | S-M, L-XL | yes |
| `1#black/Pink/Blue/Ins Green Premium` | S-M, L-XL, XX-L | **no** — pink/blue/bright green |

Six packs, five of them usable. The other eight packs on the listing (Coffee, Nude, White,
Turmeric, Sunshine Yellow, Light Purple, Brown, Grey Brown, Naked Sand, Light Grey) are
**No Pockets only**.

## Which six colours

Across the five usable Two-Pockets packs there are exactly **five distinct colours**:

| Supplier colour | Packs containing it |
|---|---|
| Black | 5 of 5 |
| Navy | 4 |
| Dark Grey / Gray | 3 |
| Army Green | 2 |
| Wine / Wine Red | 2 |

There is no sixth colour to have. Adding any one of Coffee, Nude, Pink, White, Light Grey
or Brown adds **zero** shippable packs, because each of those only appears in a pack whose
other three colours are also outside the set. I checked all of them.

So the recommendation is five colours that work plus one that is a brand decision:

| # | Celeste name | Supplier colour | Hex | Photos today |
|---|---|---|---|---|
| 1 | **Black** | Black | `#000000` | 11, correct |
| 2 | **Carbon** | Dark Grey / Gray | `#3C4044` | 10, correct |
| 3 | **Midnight Navy** | Navy | `#1B2A41` | 10, **wrong colour** (was Volcanic Ash) |
| 4 | **Army Olive** | Army Green | `#4B5320` | 11, **wrong colour** (was Grass Grey Green) |
| 5 | **Evening Red** | Wine / Wine Red | `#5E2129` | 10, check against supplier wine |
| 6 | **Hot Fudge** | Coffee | `#4A332A` | 10, correct — **but see below** |

Against V3 that is: **Volcanic Ash and Grass Grey Green are gone**, renamed to Midnight
Navy and Army Olive. Renaming rather than re-cutting the option kept all 96 variants, their
inventory and their supplier mappings intact.

### Hot Fudge is the open question

Coffee exists only in `Black/Coffee/Grey Brown/Naked Sand` and
`Black/Dark Grey/Coffee/Nude`, both **No Pockets**, and both needing two more colours we do
not carry. So **Hot Fudge cannot be fulfilled from one pack**. The gate therefore never
lets a shopper select it — the test suite asserts exactly that. It sits on the page as a
sixth swatch that is always greyed out, which is worse than not being there.

Three ways out, your call:

1. **Drop it — five colours.** Honest, and every swatch works. My recommendation.
2. **Keep six, accept two packs** whenever Hot Fudge is chosen. Doubles unit cost on those
   orders ($9.90/pair) and leaves remainder stock.
3. **Switch to the No Pockets line** and stop selling pockets. That opens Coffee, Nude,
   White, Light Grey, Brown and more — but the PDP would need its pocket claims removed,
   and pockets are one of the four benefit blocks.

## The combinations the page allows

Five sets, order-independent (two Blacks and a Navy is the same pack whichever rail they
were picked on). Stored on the product as `custom.pdp_allowed_colour_sets`, mirrored in
`data/allowed-colour-sets.json`.

| Shopper sees | The four pairs | Pack to order |
|---|---|---|
| All Black | Black, Black, Black, Black | `2#black` |
| Black + Navy + Carbon | Black, Black, Midnight Navy, Carbon | `Black/Black/Navy/Dark Grey` |
| Carbon + Wine + Navy | Black, Carbon, Evening Red, Midnight Navy | `3#black/Gray/Wine/Navy` |
| Carbon + Navy + Olive | Black, Carbon, Midnight Navy, Army Olive | `Black/Dark Grey/Navy/Army Green` |
| Navy + Olive + Wine | Black, Midnight Navy, Army Olive, Evening Red | `Black/Navy/Army Green/Wine Red` |

Every set contains Black, because every pack the supplier sells contains Black.

**How it behaves.** Rail 1 is free. Picking on any rail keeps the rails before it and
refills the ones after it from whichever pack still fits, so the page is never sitting on a
mix that cannot be shipped and no rail is ever left with nothing to pick. Colours that
cannot start a pack from the current state are greyed out and unclickable. `test_gate.js`
walks every rail × every colour three picks deep and asserts both properties.

## Two mismatches that are not fixed and need a decision

**Sizes do not line up.** The supplier sells paired sizes; Celeste sells eight.

| Celeste size | Two-Pockets supplier size |
|---|---|
| XS | **nothing** |
| S, M | Small-Medium (one SKU) |
| L, XL | Large-X-Large (one SKU) |
| 2XL | XX-Large |
| 3XL | 3X-Large — **`2#black` only** |
| 4XL | **nothing** in Two Pockets |

So V5 currently sells XS and 4XL that cannot be bought from this supplier at all, and 3XL
in anything but all-black. The `Black/Navy/Army Green/Wine Red` pack has no XX-Large, so
2XL is unavailable in that combination.

**The offer has no discount behind it.** There is no Buy-2-Get-2-Free discount on the
store — I paginated the whole discount list. The page adds four lines and flags two with
`_sb_free`, but `_sb_free` is a label, not a price: without a discount the shopper is
charged 4 × $49.95 = $199.80 instead of $99.90. This is the one thing that must exist
before V5 goes anywhere near live, and creating it changes live pricing, so it is left for
you to approve.

## Economics, for reference

At $4.95 a pair the four-pack costs $19.79. Selling four for $99.90 is a $80.11 gross
margin before shipping and fees — against V3's Buy-2-Get-1-Free, which sells three for
$99.90 on a $14.84 pack cost.
