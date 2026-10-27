# V5.0 — two offers, two suppliers, one palette

Read off both live Amazon listings on 2026-10-26, from each listing's own variation table
rather than its rendered swatches, which duplicate.

| | Buy 1 Get 1 Free | Buy 2 Get 2 Free |
|---|---|---|
| Supplier | **Leafigure** 2-Pack High Waist Leggings with Pockets | **CAMPSNAIL** 4 Pack Leggings |
| ASIN | `B0D6B1RTF4` | `B07XSL9HWL` |
| Pack | 2 pairs, $12.99 = **$6.50/pair** | 4 pairs, $19.79 = **$4.95/pair** |
| Rating | 4.3 / 9,835 | 4.4 / 30,917 |
| Pockets | **standard on every item** | an option — we must buy "Two Pockets" |
| Packs usable | **14** | **5** |
| Colours sellable | **all 6** | **5** (no Hot Fudge) |
| Celeste page | `…-v5-0-bogo` | `…-v5-0` |
| Bag | 2 lines, 1 free | 4 lines, 2 free |
| Shopper pays | $49.95 (was $99.90) | $99.90 (was $199.80) |

## The thing that decides everything

Neither supplier sells single pairs. Both sell **fixed packs**, and the "colour" option on
each listing is a whole pack — `Black/Navy Blue` is one Leafigure SKU,
`Black/Dark Grey/Navy/Army Green` is one CAMPSNAIL SKU. So neither page can let a shopper
pick freely: four free picks over six colours is 126 combinations against five CAMPSNAIL
can box, and two free picks is 36 against fourteen from Leafigure.

Both pages are therefore built the other way round: **the picks are constrained to packs
that exist**, and each order line is tagged with the pack and, where the size maps, the
exact ASIN to buy (`_sb_pack`, `_sb_pack_asin`).

## The six colours

The two suppliers' pocket lines intersect on exactly five colours, and Leafigure adds a
sixth. That is where the palette comes from — it is not a brand choice, it is what both
suppliers can actually ship.

| # | Celeste name | Leafigure (2-pack) | CAMPSNAIL (4-pack) | Hex | Photos |
|---|---|---|---|---|---|
| 1 | **Black** | Black | Black | `#000000` | 11, correct |
| 2 | **Carbon** | Grey | Dark Grey / Gray | `#3C4044` | 10, correct |
| 3 | **Midnight Navy** | Navy Blue | Navy | `#1B2A41` | 10, **wrong colour** |
| 4 | **Army Olive** | Army Green | Army Green | `#4B5320` | 11, **wrong colour** |
| 5 | **Evening Red** | Red | Wine / Wine Red | `#5E2129` | 10, check hue |
| 6 | **Hot Fudge** | Brown | **—** | `#4A332A` | 10, correct |

**Hot Fudge is the difference between the two offers.** Leafigure sells Brown both as a
solid 2-pack and as Black/Brown, so it is fully sellable on Buy 1 Get 1. CAMPSNAIL only
has Coffee in two No-Pockets packs whose other three colours we do not carry, so it is not
sellable on Buy 2 Get 2 — and so it simply **is not on that page**.

That is why "show only what can be selected" is the right rule rather than greying out: it
lets one palette and one product library serve two offers whose fulfilment differs, with
no dead swatches on either page.

Colours deliberately left out: Teal, White, Purple, Pink, Royal Blue (Leafigure), and
Nude, Light Grey, Grey Brown, Naked Sand, Turmeric, Sunshine Yellow, Light Purple
(CAMPSNAIL, No-Pockets only). None of them is sellable on both offers, and several are off
brand.

### If you ranked the 2-pack supplier on its own, Teal would beat Evening Red

Worth saying plainly, because it is a real trade-off rather than a detail. Ranked by what
Leafigure can ship, a colour is strongest when it has a **solid** 2-pack — that is what
lets a shopper have two matching pairs rather than one pair plus a Black:

| Leafigure colour | Solid 2-pack | Paired with Black | Celeste equivalent |
|---|---|---|---|
| Black | yes | — | Black |
| Grey | yes | yes | Carbon |
| Brown | yes | yes | Hot Fudge |
| Navy Blue | yes | yes | Midnight Navy |
| Army Green | yes | yes | Army Olive |
| **Teal** | **yes** | yes | none |
| Red | **no** | yes | Evening Red |
| White, Purple, Pink, Royal Blue | no | yes | none |

So the top six for this supplier in isolation would be Black, Grey, Brown, Navy Blue, Army
Green and **Teal** — with Red seventh, because it is the only one of the six current
colours with no solid pack.

I kept **Evening Red** over Teal anyway, for three reasons: Teal does not exist on the
4-pack supplier at all, so it could never appear on the Buy 2 Get 2 page and the two
offers would stop sharing one palette; Evening Red already has ten photographs on the
product while Teal would need a whole new colourway generated; and a bright teal sits
outside the muted palette the rest of the range uses.

The cost of that choice is the one asymmetry on the page: Evening Red can only ever be
bought beside Black on Buy 1 Get 1. If you would rather have six colours that each come as
a matching pair, swapping Evening Red for Teal is an edit to `data/allowed-colour-sets.json`
plus `sync_metafields.py --write` plus a Teal photo set — no theme change.

## Buy 1 Get 1 Free — 14 packs

Leafigure sells its two cuts as different items with different colourways, so the sets
depend on the Length selected. `Regular` is the ankle-length cut; `Capri` is the shorter
one.

**Full Length → Leafigure Regular — 10 packs, all six colours**

| The two pairs | Supplier pack |
|---|---|
| Black + Black | `Black` |
| Carbon + Carbon | `Grey` |
| Midnight Navy + Midnight Navy | `Navy Blue` |
| Army Olive + Army Olive | `Army Green` |
| Hot Fudge + Hot Fudge | `Brown` |
| Black + Carbon | `Black/Grey` |
| Black + Midnight Navy | `Black/Navy Blue` |
| Black + Army Olive | `Black/Army Green` |
| Black + Evening Red | `Black/Red` |
| Black + Hot Fudge | `Black/Brown` |

Five colours can be had as a matching pair; **Evening Red cannot** — there is no solid Red
2-pack, so Evening Red only ever arrives alongside Black. Pick Evening Red on rail 1 and
rail 2 shows Black and nothing else.

**7/8 Length → Leafigure Capri — 4 packs, four colours**

| The two pairs | Supplier pack |
|---|---|
| Black + Black | `Black` |
| Black + Carbon | `Black/Grey` |
| Black + Midnight Navy | `Black/Navy Blue` |
| Black + Army Olive | `Black/Green` |

Every Capri pack contains Black, there are no matching pairs, and **Evening Red and Hot
Fudge disappear entirely** on 7/8. The picker re-derives this when the Length changes.

Two caveats on this cut: Capri is normally mid-calf whereas Celeste calls the option "7/8",
so the mapping is the closest available rather than exact — worth a look before launch.
And the Capri pack is labelled `Black/Green`, not `Black/Army Green`; it is probably the
same olive, but it is a different label on the listing.

## Buy 2 Get 2 Free — 5 packs

CAMPSNAIL has no length dimension at all, so these apply to both Celeste lengths — which
is itself worth noting: the supplier has one garment length and the page sells two.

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
no rail is ever left with nothing shown, and that every pack the owner listed can actually
be reached. 38 checks.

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
commercial call, not a script's — but it tags such a line `_sb_pack_size: UNSUPPLIED` so
it cannot look fillable on the order.

The right fix is in the data, not the theme: set those variants unavailable, so the cart,
the checkout and every other surface agree. Say the word and that is a short run.

## Economics

| | Buy 1 Get 1 | Buy 2 Get 2 |
|---|---|---|
| Shopper pays | $49.95 | $99.90 |
| Pack cost | $12.99 | $19.79 |
| Gross margin | **$36.96** | **$80.11** |
| Margin per pair delivered | $18.48 | $20.03 |

Before shipping, fees and returns. Buy 2 Get 2 is the better deal per pair delivered and
the bigger basket; Buy 1 Get 1 has the wider colour range and the lower entry price.

## Still open on both

**There is no discount behind either offer.** Neither a Buy-1-Get-1 nor a Buy-2-Get-2
automatic discount exists on the store — `_sb_free` is a label, not a price. Without one,
Buy 1 Get 1 charges $99.90 instead of $49.95 and Buy 2 Get 2 charges $199.80 instead of
$99.90. This is the one thing that must exist before either page goes live, and creating it
changes live pricing, so it is left for the owner.
