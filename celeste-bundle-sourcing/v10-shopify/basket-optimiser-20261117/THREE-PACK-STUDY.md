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

## Price sensitivity

Because only 2 of 23 prices are confirmed, the same study was re-run at a flat price per pack.
The $19.99 row reproduces the headline figure exactly, which also confirms the overlay is not
being double-applied.

| Price per 3-pack | Added saving | Per order | Orders cheaper |
|---:|---:|---:|---:|
| $15.99 | $8,742.79 | $1.79 | 1,255 |
| $16.99 | $7,340.56 | $1.51 | 1,232 |
| $17.99 | $6,012.52 | $1.23 | 1,106 |
| $18.99 | $4,749.68 | $0.97 | 1,067 |
| **$19.99** | **$3,532.65** | **$0.73** | **734** |
| $20.99 | $2,670.67 | $0.55 | 666 |
| $21.99 | $1,911.07 | $0.39 | 466 |
| $23.99 | $1,015.71 | $0.21 | 398 |

**The decision is robust; the magnitude is not.** Every dollar on the price costs roughly $1,000 to
$1,400 of saving in the $16–$20 band, so a $2 error in the modelled price moves the answer by about
40%. But the saving never turns negative — a pack that is not worth buying simply is not chosen —
and even at a pessimistic $23.99 it still contributes $1,015.71, about **8x the 6-pack's $120.46**.

It out-earns the **4-pack's $3,010.84** as long as a pack costs under roughly **$20.60**.

So: worth building across the whole plausible price range. Worth building *ahead of* the 6-pack at
any price. Whether it is the second or third most valuable pack size depends on the 21 prices that
were not read.

## Prices confirmed, and the Shopify product built (2026-11-18)

**All 23 prices are now read, not modelled.** Amazon blocks automated agents outright — the page
returns *"Continued access by an unauthorized AI agent violates Amazon's Conditions of Use"* — so
they came through **AutoDS**, the licensed Amazon supplier-data integration, which returns `price`,
`shipping_price` and `inventory_status` per child ASIN.

The flat $19.99 assumption was very nearly right. Two exceptions:

| ASIN | Variant | Modelled | Actual |
|---|---|---:|---:|
| `B0F1XLKBXN` | 01 Black/Black/Black, 3X-Large | $19.99 | **$21.59** |
| `B0F9P1PGLD` | 18 Black/Burgundy/a Green, XX-Large | $19.99 | **$17.99** |

All 23 are in stock with free shipping. Re-running on the real numbers moves the saving from
$3,532.65 to **$3,537.24** — $0.7260 an order, 764 orders picking a 3-pack. The conclusion is
unchanged, and the sensitivity table above now reads as margin of safety rather than open risk.

### The Shopify product

`gid://shopify/Product/8082244010035` — *UltraSculpt V10 - 3 Pair Fixed Pack*,
handle `ultrasculpt-v10-packs-3`, **DRAFT**.

- 7 colourways x 3 size bands, plus 3X-Large and 4X-Large on the all-black mix = **23 variants**
- every variant `CONTINUE`, tracked, with its **true** per-variant cost
- `THREE-PACK-VARIANT-TO-ASIN.csv` is the AutoDS mapping sheet; `GYMGUN-PRICES-CONFIRMED.csv` is
  the price readback

**Price is set to $89.95 and that figure is a judgement call, not a derived one.** The 2-pack sells
at $64.95 and the 4-pack at $114.95 because each matches a real customer offer (B1G1F, B2G2F).
**There is no three-pair offer**, so nothing determines this number; $89.95 simply sits between the
two. It only matters if a shopper ever reaches the product, which is why it should stay out of
anything merchandised.

### Published 2026-11-18 — ACTIVE, Online Store only

`publishedAt 2026-11-18T20:46:08Z`, published to the Online Store publication alone, matching the
2-pack and 4-pack. Verified purchasable with `draftOrderCalculate` across two variants including
the 3X-Large: both resolved at $89.95, `platformDiscounts: []`, `totalDiscounts: $0.00`, no
warnings. So no automatic discount or Function reaches it.

### AutoDS mapping — DONE 2026-11-18, all 23

The sync landed on a later attempt (untracked 463 → 464) and the product mapped cleanly.

| | |
|---|---|
| AutoDS product | `6afe1027816b93d25b526687` |
| Variants mapped | **23 / 23**, 23 distinct ASINs |
| AutoDS stock | **23 available, 0 on hold, 0 out of stock** |
| BUY range | **$17.99 – $21.59** |
| SELL | $89.95 |
| Capri rows | **0** |

The BUY range is exactly the two outlier prices bracketing the line, which independently confirms
the per-variant costs resolved rather than collapsing to one figure.

**AutoDS pre-filled nothing** — all 23 rows came up blank, because the Shopify colour names
(`3 Packs - Black/Grey/Navy`) look nothing like GYMGUN's (`02 Black/Dark Gray/Navy`). That is the
2-pack's situation, not the 4-pack's, so every row was set explicitly.

Verified three ways before submitting and again after saving: the committed ASIN per row, that every
one is `Full Length with Pockets` (30 of the listing's 103 children are Capri), and that each ASIN's
own size and colour code match the row it landed in. Tag moved to `autods-mapped-2026-11-18`.

Readback: `AUTODS-THREEPACK-READBACK-20261118.csv`.

### The earlier attempt — blocked on sync

**The product is not yet visible in AutoDS**, so the 23 variants could not be mapped. AutoDS only
maps what it has pulled from the store, and it had not detected a product created minutes earlier.

`Settings → Store Settings → Resync Store` is the documented mechanism — *"mark all your listed
products that are not on AutoDS as 'Untracked'"* — and it was triggered twice. The untracked count
stayed at 463 and the 3-pack did not appear, so the sync is either still queued or runs on AutoDS's
own schedule.

**Nothing was damaged by the resync**, which is the thing worth checking, since resync also removes
products no longer listed. Verified afterwards:

| Product | Variants | On hold | BUY range |
|---|---:|---:|---|
| 2-pack `8063828328499` | 30 | 0 | $12.99 – $14.99 |
| 4-pack `8063827378227` | 20 | 0 | $19.99 – $24.99 |

Both unchanged. Tracked count still 35.

When the 3-pack surfaces in Untracked, the mapping is the same short job as the other two:
Connect → Amazon / United States → `B0DL9W32B5` → map 23 rows from
`THREE-PACK-VARIANT-TO-ASIN.csv`. The two traps still apply — **filter `team_name` to
`Full Length with Pockets`**, since 30 of the listing's 103 children are Capri, and verify every
committed Buy ID by reading it back rather than trusting the UI's success report.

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
