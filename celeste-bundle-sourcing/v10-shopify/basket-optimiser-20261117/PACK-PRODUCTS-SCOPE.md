# Pack products as AutoDS-mappable SKUs — what to build, and the missing link

Assessment of routing baskets through AutoDS by giving each supplier pack its own Shopify product,
rather than having middleware buy from Amazon directly.

**The idea is sound and better than buying direct**, because AutoDS keeps doing the purchasing —
buyer accounts, "Fulfilled by AutoDS", tracking sync — instead of you rebuilding that. But it needs
one piece that does not exist yet, covered under *The missing link*.

## How much of the saving each product is worth

Measured by re-running all 4,872 orders with only some pack families available:

| Build | Total saving | Share | Avg/order |
|---|---:|---:|---:|
| Singles only (today) | $0 | 0% | $0 |
| **2-pack only** | **$32,150** | **91.1%** | **$6.60** |
| 2-pack + 4-pack | $35,161 | 99.7% | $7.22 |
| All three | $35,282 | 100% | $7.24 |

**The 6-pack product is not worth building.** It adds 0.3% — about 2.5 cents per order — because
composing from 2-packs almost always beats a fixed 6-pack mix. Across the whole book the six-packs
are chosen 22 times; the two-packs are chosen about 7,540 times.

## Status: the 2-pack product is now complete (2026-11-17)

The 18 missing variants were created on `8063828328499`, taking it from 12 to **30**. The `Color`
option now carries all ten usable Leafigure mixes.

| Added | SKU prefix | Celeste contents | Sizes |
|---|---|---|---|
| Grey | `CLX-V10-P2-TWO5-*` | 2x Volcanic Ash | SM / LXL / 2XL |
| Brown | `CLX-V10-P2-TWO6-*` | 2x Hot Fudge | SM / LXL / 2XL |
| Navy Blue | `CLX-V10-P2-TWO7-*` | 2x Carbon | SM / LXL / 2XL |
| Army Green | `CLX-V10-P2-TWO8-*` | 2x Grass Grey Green | SM / LXL / 2XL |
| Black/Red | `CLX-V10-P2-TWO9-*` | Black + Evening Red | SM / LXL / 2XL |
| Black/Brown | `CLX-V10-P2-TWO10-*` | Black + Hot Fudge | SM / LXL / 2XL |

Each carries `inventoryPolicy: CONTINUE` and a unit cost of $14.99. Verified by read-back:
**30 variants, 30 distinct ASINs, and every one of the 7,540 two-pack garment-uses in the basket
book is now covered — zero gaps.** `TWO-PACK-VARIANT-TO-ASIN.csv` is the mapping sheet.

### All 30 variants are now consistent (2026-11-17)

The original 12 were still `inventoryPolicy: DENY` with no unit cost. They are now `CONTINUE` and
carry their true supplier cost. **Not a flat $14.99** — the 2x Black pack is cheaper in the two
smaller bands, and copying the $14.99 across would have overstated margin on the single most-used
mix in the book:

| SKU | Pack | Unit cost |
|---|---|---:|
| `CLX-V10-P2-TWO2-SM` | 2x Black, Small-Medium | **$12.99** |
| `CLX-V10-P2-TWO2-LXL` | 2x Black, Large-X-Large | **$13.99** |
| all 28 others | — | $14.99 |

Verified two ways: a live read-back of all 30 variants, and a script cross-checking every SKU, ASIN
and cost in `TWO-PACK-VARIANT-TO-ASIN.csv` against `catalog.TWO_PACKS`. All three sources agree.

### Published 2026-11-17 — ACTIVE, Online Store only

On the owner's instruction the 2-pack product is now `ACTIVE` with
`publishedAt 2026-11-17T23:29:53Z`, published to **one** channel:

| Channel | Published |
|---|---|
| Online Store (`Publication/142076444723`) | **yes** |
| Shop, POS, Google, Facebook, TikTok, Amazon, Shopify Collective, FERMAT, CELESTELAMOUR, AfterShip | no |

That matches how the live V10 PDP itself is published — Online Store and nothing else — so the pack
stays out of every feed, marketplace and the Shop app. The 4-pack (`8063827378227`) and 6-pack
(`8063827443763`) are untouched and remain DRAFT.

**Verified purchasable, not just published.** `draftOrderCalculate` with one old variant
(`CLX-V10-P2-TWO2-2XL`) and one new one (`CLX-V10-P2-TWO5-SM`) returned both lines at $64.95,
2 of 2 quantity, no warnings and no alerts. This is the check that clears the
*ACTIVE-but-unpublished → "Cannot find variant"* trap, where an add either 422s or silently drops
the line.

**No discount touches the pack.** The same calculation returned `platformDiscounts: []` and
`totalDiscounts: $0.00`, with `appliedDiscount: null` on both lines — so none of the automatic
discounts or discount Functions in the store (B2G1F, B1G1F, Kaching Upsell, Fermat, UpPromote)
reaches it. That was the live risk worth testing: a Function's scope is not readable from the API,
so running the real pricing engine is the only way to know.

Store-wide `AllDiscountItems` codes (`WELCOME15` −$5, the UpPromote `DISC…` 10%) do apply, as they
already do to every product including the live PDP. Not new exposure, but true.

**Not verified:** the storefront HTML render. Both `celestelamour.com` and the myshopify origin
returned `429 local_rate_limited` to the `CelesteQAbot` UA at the time of publishing, so the PDP
was never fetched. The Admin API and the pricing engine are the evidence above; the rendered page
is not.

### Mapped in AutoDS 2026-11-17 — all 30, zero on hold

The product is now **tracked** in AutoDS (`platform.autods.com/products/6af3c8c2dd5cc41e556af1e6&2`),
connected to the Leafigure Amazon US listing, with a Buy ID on every one of the 30 variants.
`AUTODS-TWOPACK-READBACK-20261117.csv` is the readback.

| | |
|---|---|
| Variants mapped | **30 / 30**, 30 distinct ASINs |
| AutoDS stock | **30 available, 0 on hold, 0 out of stock** |
| BUY range | $12.99 – $14.99 |
| SELL range | $64.95 – $64.95 |
| Stock Monitoring | **off** (verified) |
| Price Monitoring | **off** (verified) |

Monitoring being off matters: with Price Monitoring on, AutoDS would rewrite the $64.95 from supplier
cost. Both were read from Settings, not assumed.

This is better than the singles, where three ASINs are still held by AutoDS. Here nothing is held,
so every two-pack basket is buyable today.

The Shopify tag was moved from `autods-mapping-pending` to `autods-mapped-2026-11-17`, since that
tag exists to record exactly this state and a stale one gets trusted forever.

#### Two traps this hit, worth knowing before mapping the 4-pack

**1. The listing contains Capri decoys.** Of its 63 supplier variants, **19 are `Fit Type: Capri`** —
the same family that swallowed the earlier CSV import (everything resolved to Capri `B0FVXS9SZW`).
Colour and size alone do not identify a variant; fit type is a third axis. Every one of the 30
mapped here was confirmed `Fit Type: Regular`.

**2. The dropdown silently writes to the previous row.** Selecting into row *i* while row *i−1*'s
dropdown was still open committed the value to **row *i−1***. On the first pass this put the wrong
ASIN on 6 rows and left 10 empty, while the UI reported success on every one. Nothing on screen
showed it.

The fix: force-close any open dropdown and wait for it to go, confirm the intended select carries
`ant-select-open` **before** picking, then re-read the committed value and retry on mismatch.

The lesson is the general one: a per-row UI that reports success per row can still write to the
wrong row. Verify by reading the committed value back, keyed to the row, never by trusting the
click. The final check here parsed all 30 rows out of the saved product page and compared ASIN,
price and stock against the catalogue — three sources agreeing.

## The 4-pack is live and mapped too (2026-11-17)

`8063827378227` went through the same route in one pass: 20 variants set to `CONTINUE` with their
true cost, published ACTIVE to **Online Store only**, then connected in AutoDS.

| | 2-pack | 4-pack |
|---|---|---|
| Shopify product | `8063828328499` | `8063827378227` |
| AutoDS product | `6af3c8c2dd5cc41e556af1e6` | `6af3c8c2dd5cc41e556af1e4` |
| Variants mapped | 30 / 30 | **20 / 20** |
| AutoDS stock | 30 avail, 0 held | **20 avail, 0 held** |
| BUY range | $12.99 – $14.99 | **$19.99 – $24.99** |
| SELL | $64.95 | **$114.95** |
| Published to | Online Store only | Online Store only |

Together they carry **99.7%** of the available saving. The 6-pack stays DRAFT and unmapped — it is
worth 0.3%, about 2.5 cents an order, and is chosen 22 times in the whole book against roughly 7,540
for the two-packs.

**Unit cost is not flat here either.** The `Black/Grey/Navy/Wine` mix is **$19.99** while the other
three are $24.99 — and it is the *most-used* four-pack in the book (126 of the 365 uses). A flat
$24.99 would have overstated cost on exactly the wrong one. Same shape of trap as `2x Black` on the
2-pack; worth assuming it recurs rather than checking only when something looks odd.

**All 20 four-pack ASINs are used by the book**, 365 times in total, so every variant earns its
place and none is missing.

### The 4-pack auto-matched; the 2-pack could not

AutoDS pre-filled all 20 rows itself, and **every one agreed with the catalogue**. The reason is
worth keeping: the CHRLEISURE listing's Color labels are *identical strings* to the Shopify option
values (`4 Packs - Black/Grey/Navy/Wine`), so an exact label match was available. The Leafigure
2-pack had short Shopify colours (`Grey`, `Navy Blue`) plus a Fit Type axis, so nothing matched and
every row came up blank.

This is a convenience, not a guarantee: the four-pack listing has 85 variants including near-misses
like `Black/Cassis/Army Green/Brown` and `Black/Light Grey/Navy/Pink`. The auto-match was verified
row by row against the catalogue before submitting, not accepted because it looked filled in. A
pre-filled form is a claim, not a result.

### What publishing exposes, and why it could not be avoided

The product sits in three collections. None is a merchandising decision — **all three are
catch-alls that match essentially the whole catalogue**, so there was no membership to remove:

| Collection | Rule | Members |
|---|---|---:|
| `avada-best-sellers` "Best Sellers" | price > $0 AND type ≠ `mws_apo_generated` | 498 |
| `all` "Products" | type ≠ `mws_apo_generated` | 498 |
| `free-item-code-eligible` | vendor ≠ Gymshark AND type ≠ `mws_apo_generated` | 330 |

`avada-best-sellers` is **not** the hand-ordered best-seller list — that is the separate manual
`bestsellers` collection. Removing the pack from these would mean either rewriting a store-wide
collection rule or changing the product's vendor/type, both worse than the exposure.

So the pack is reachable at `/products/ultrasculpt-v10-packs-2`, in `/collections/all`, and in
storefront search. It is in no curated collection and no navigation menu. If that is too much
visibility, the lever is the Online Store publication itself, not the collections.

## What the existing draft products cover

| Product | Status | Variants | Verdict |
|---|---|---:|---|
| V10 - 2 Pair Fixed Pack `8063828328499` | DRAFT | 12 | **incomplete — missing the 6 most-used mixes** |
| V10 - 4 Pair Fixed Pack `8063827378227` | DRAFT | 20 | complete, matches what baskets use |
| V10 - 6 Pair Fixed Pack `8063827443763` | DRAFT | 24 | complete, but not worth using |

The 2-pack draft holds four mixes — Black solid, Black/Grey, Black/Navy Blue, Black/Army Green. The
basket book uses **ten**, and the six it is missing are the most valuable ones:

| Mix needed | Times chosen | In the draft? |
|---|---:|---|
| 2x Grass Grey Green | 1,356 | **missing** |
| 2x Hot Fudge | 1,345 | **missing** |
| 2x Carbon | 1,296 | **missing** |
| 2x Volcanic Ash | 1,148 | **missing** |
| Black + Evening Red | 551 | **missing** |
| Black + Volcanic Ash | 456 | yes |
| Black + Grass Grey Green | 372 | yes |
| Black + Carbon | 366 | yes |
| Black + Hot Fudge | 326 | **missing** |
| 2x Black | 324 | yes |

The four **solid-colour** 2-packs are the top four items in the entire book and none of them is in
the draft. As it stands the draft covers about 20% of 2-pack usage.

**The build is therefore small: add 6 mixes × 3 size bands = 18 variants to the 2-pack product**,
taking it from 12 to 30. The 4-pack needs nothing. The 6-pack can stay in draft, unused.

Supplier ASINs for the six missing mixes are already in `catalog.py` under `TWO_PACKS`.

## The missing link

AutoDS buys what is in a connected store's **orders**. The customer's order contains six V10 lines
from product `8057659490355`, which map to Walifrey singles. For AutoDS to buy a 4-pack and a
2-pack, **an order has to contain those pack lines**. Creating the products and mapping them does
not by itself put them in front of AutoDS.

There are only two ways to get them there:

**1. Edit the customer's order** — remove the six V10 lines, add the pack lines. Not recommended: it
rewrites the record of what the customer bought, can fire notification emails, and makes returns and
refunds incoherent. The customer chose six colours; their order should say so.

**2. Create an internal order holding the basket** — middleware creates a second, non-customer-facing
Shopify order containing only the pack lines, carrying the customer's shipping address. AutoDS sees
it, buys the packs, and ships to the customer. The middleware then copies the tracking onto the real
order and fulfils it. The customer's order is never touched.

Option 2 is what makes this architecture work.

### What option 2 costs

- **Two Shopify orders per bundle purchase.** The internal one must be tagged and excluded from
  revenue, AOV and conversion reporting — the same discipline already used to exclude Trybe and test
  orders.
- **Customer notifications must be suppressed** on the internal order.
- **The singles mapping has to stop firing**, or AutoDS buys singles for the real order *and* packs
  for the internal one. That means unmapping the 96 V10 variants, or scoping Auto Order away from
  them if AutoDS allows it per product.
- **That removes the fallback.** Today, if middleware is down, Auto Order still fulfils at singles
  cost. Under option 2 there is one purchase path, and if the middleware fails nothing is bought.

## Comparison

| | Pack products + internal orders | Middleware buys Amazon direct |
|---|---|---|
| PDP / cart / checkout | untouched | untouched |
| Customer's order | untouched | untouched |
| Who buys | **AutoDS** | your code |
| Amazon credentials / buyer accounts | AutoDS handles | you build and maintain |
| Tracking sync | AutoDS handles | you build |
| Shopify order count | doubled | unchanged |
| Analytics | needs tag exclusion | clean |
| Fallback if middleware dies | none | Auto Order still works |

Routing through AutoDS is the stronger option **if** the internal-order bookkeeping is acceptable,
because the hard part — actually purchasing on Amazon reliably, with tracking — is the part AutoDS
already does and you are already paying for.

## Recommended scope if this is taken forward

1. Add the **6 missing 2-pack mixes** (18 variants) to `8063828328499`. That alone is 91% of the
   saving.
2. Leave the 4-pack as-is; include it for the last 8.6%.
3. **Skip the 6-pack.** It is 0.3%.
4. Map the new pack variants in AutoDS through the **Connect screen**, not the CSV — the same
   per-variant route used for the 96 singles. Pack SKUs (`CLX-V10-P2-*`) are unique, so the SKU
   collision problem does not apply here, but the UI route is still the proven one.
5. Decide the fallback question before unmapping the singles.
