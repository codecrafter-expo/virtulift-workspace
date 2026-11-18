# Would a GYMGUN 3-pack make the basket book cheaper?

Assessment of adding GYMGUN's 3-pack (`B0DL9W32B5` family) as a fourth pack size
alongside the Leafigure 2-packs, CHRLEISURE 4-packs and LZYVOO 6-packs.

**Verdict: yes, and it is worth more than the 4-pack was.** It adds **$3,532.65** across the
4,872-row book — $0.73 an order, 1.61% of current spend — against $3,010.84 for the 4-pack and
$120.46 for the 6-pack. Run it with `three_pack_study.py`.

The number rests on a price confirmed for only 2 of 23 ASINs. See *What would change the answer*.

## What the listing actually is

103 child ASINs across three axes: `team_name`, `size_name`, `color_name`.

| Axis | Values |
|---|---|
| team_name | **Capri with Pockets**, Full Length with Pockets |
| size_name | Small-Medium, Large-X-Large, XX-Large, 3X-Large, 4X-Large |
| color_name | 25 colour triples |

### Trap 1 — the Capri axis, again

**30 of the 103 children are Capri.** `catalog.py` states the rule plainly: every item is Full
Length / Regular, and Capri is never substituted. This is the third time this family of listings
has carried a Capri axis, and it is what resolved the whole earlier CSV import to Capri
`B0FVXS9SZW`. Colour and size do not identify a GYMGUN variant; fit type is a third axis and has
to be filtered first.

### Trap 2 — most of the colours do not exist in the Celeste palette

A fixed pack is useless unless **every** colour in it maps. Of 25 triples, **7** do:

| GYMGUN triple | Celeste contents |
|---|---|
| 01 Black/Black/Black | 3x Black |
| 02 Black/Dark Gray/Navy | Black + Volcanic Ash + Carbon |
| 04 Black/Black/Dark Gray | 2x Black + Volcanic Ash |
| 05 Black/Gray/Burgundy | Black + Volcanic Ash + Evening Red |
| 07 Black/Gray/Army Green | Black + Volcanic Ash + Grass Grey Green |
| 12 Black/Dark Gray/Brown | Black + Volcanic Ash + Hot Fudge |
| 18 Black/Burgundy/a Green | Black + Evening Red + Grass Grey Green |

The other 18 carry pink, purple, teal, orange, leopard, camo, khaki, "Yunwu Grey" or two
indistinguishable greys. Dead for this purpose.

Mix 18's "a Green" was ambiguous from the listing text and the owner confirmed it as Grass Grey
Green on 2026-11-18. It earns its place: it is the **only usable triple without Volcanic Ash**, so
it reaches orders the other six cannot, lifting the colour-fit ceiling from 30.4% to **36.1%**.

## How often it can be used at all

Before price enters, how often can a usable mix fit *inside* what the customer chose?

| Tier | Rows where some mix fits |
|---|---|
| B1G1F (2 pairs) | **0 of 1,344** — two pairs cannot absorb a three-pack |
| B2G2F (4 pairs) | 240 of 1,008 (23.8%) |
| B3G3F (6 pairs) | 1,520 of 3,696 (41.1%) |
| **All** | **1,760 of 4,872 (36.1%)** |

That is the ceiling. The measured figure below is lower because fitting is not the same as being
cheaper than the 2-pack and 4-pack compositions it competes with.

## Measured result

Modelled at **$19.99** a pack, Full Length only, with the size cascade applied exactly as the live
optimiser applies it.

| | |
|---|---|
| Current book cost | $219,386.01 |
| Extra saving from 3-packs | **$3,532.65** |
| As a share of current spend | 1.610% |
| Per order | **$0.7251** |
| Orders that pick a 3-pack | 753 (15.5%) |
| Orders that get cheaper | 734 (15.1%) |
| Garments shipped a band small | **unchanged — 0 better, 0 worse** |

### Against the packs already built

| Build | Saving it contributes |
|---|---|
| 2-pack | $32,150.25 |
| 4-pack | $3,010.84 |
| **3-pack (proposed)** | **$3,532.65** |
| 6-pack | $120.46 |

The 3-pack contributes more than the 4-pack. Total saving would go from $35,281.55 to
**$38,814.20**, a 10.0% improvement on what the pack route already delivers.

### Where the wins are

Concentrated in B3G3F (636 of 734 cheaper orders) and in **black-heavy baskets**, because six of
the seven mixes are Black-plus-two and one is 3x Black. The largest single win is
**6x Black at 4XL: $59.94 → $39.98**, two 3-packs replacing six singles.

Wins spread evenly across sizes (98–105 per size), including 61 at 3XL and 62 at 4XL. Mix 01 is
the only pack in the entire catalogue that exists at **true 3X-Large and 4X-Large**.

### Why fit does not improve

Zero change in garments shipped a band small, which is worth understanding rather than assuming it
is a bug. The only mix offered at 3XL/4XL is `01`, which is all Black — and Walifrey already sells
Black singles at true 3XL and 4XL. So the 3-pack replaces correctly-sized singles with a
correctly-sized pack: cheaper, same fit. It does **not** help the three ASINs AutoDS is holding
(Hot Fudge 3XL/4XL, Carbon 4XL), because no usable GYMGUN mix offers those colours at those sizes.

## What would change the answer

**Price is confirmed for 2 of 23 ASINs.** Amazon's bot gate closed after the first two requests and
was not worked around. Both confirmed prices are $19.99:

| ASIN | Variant | Price |
|---|---|---|
| `B0DL9W32B5` | Full Length / Small-Medium / 01 Black/Black/Black | $19.99 |
| `B0DJXSLH22` | Full Length / XX-Large / 02 Black/Dark Gray/Navy | $19.99 |

The other 21 are **modelled at the same $19.99**, which is an assumption, not a reading. Both
sibling suppliers price unevenly — Leafigure's 2x Black is $12.99/$13.99/$14.99 by band, and
CHRLEISURE's Black/Grey/Navy/Wine is $19.99 against $24.99 for its siblings — so flat pricing here
is the *less* likely shape. Confirm the real 21 before committing.

**It adds a fourth fabric.** GYMGUN's blend is unrecorded; `catalog.FABRIC` would need an entry, and
it would widen fabric-mix parcels. Under the owner's "keep cheapest" policy that is allowed, but it
is a real change to what lands in a customer's box.

## If it is taken forward

1. Confirm the 21 unconfirmed prices, and the fabric blend.
2. Add `THREE_PACKS` to `catalog.py` — **Full Length rows only**, all 7 mixes.
3. Extend `resolve_basket.available_blocks` to offer them at `pairs >= 3`.
4. Rebuild `BASKET-BOOK.csv` and re-check the totals here.
5. Build the Shopify product (7 colours x 3 bands, plus 3XL/4XL on mix 01 = 23 variants),
   `CONTINUE` with per-variant cost, publish to Online Store only, map in AutoDS.

Steps 2-5 are the same shape as the 2-pack and 4-pack builds, and the same two UI traps apply:
filter fit type, and verify every row's committed Buy ID by reading it back.

## Files

- `three_pack_study.py` — the overlay study. Does not modify `catalog.py`.
- `BASKET-BOOK.csv` — the current book, used for the baseline total.
